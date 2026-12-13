"""Canonical PySpark pipeline for the Yoochoose clickstream project.

The module cleans the raw data, integrates clicks and purchases, runs the
exploratory and project-specific analyses, trains a purchase-prediction model
and writes the CSV files consumed by the Streamlit dashboard.

It is imported by ``Project_Analysis.ipynb`` (Google Colab) and can also be
executed from the command line::

    python -m src.pipeline --results-dir results
"""

from __future__ import annotations

import argparse
import os
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd
from pyspark import StorageLevel
from pyspark.ml.classification import LogisticRegression
from pyspark.ml.evaluation import (
    BinaryClassificationEvaluator,
    MulticlassClassificationEvaluator,
)
from pyspark.ml.feature import VectorAssembler
from pyspark.ml.stat import Correlation
from pyspark.sql import SparkSession, Window, functions as F

CLICK_SCHEMA = "session_id LONG, timestamp STRING, item_id LONG, category STRING"
BUY_SCHEMA = "session_id LONG, timestamp STRING, item_id LONG, price DOUBLE, quantity LONG"
MODEL_FEATURES = [
    "total_clicks",
    "unique_items_clicked",
    "unique_categories_clicked",
    "session_duration_sec",
]


# ---------------------------------------------------------------------------
# Spark session and data loading
# ---------------------------------------------------------------------------
def get_spark(app_name="YoochoosePipeline", driver_memory="4g"):
    """Create (or reuse) a local Spark session configured for this project."""
    spark = (
        SparkSession.builder.appName(app_name)
        .master("local[*]")
        .config("spark.driver.memory", driver_memory)
        .config("spark.sql.session.timeZone", "UTC")
        .config("spark.sql.shuffle.partitions", "32")
        .config("spark.ui.showConsoleProgress", "false")
        .config("spark.sql.execution.arrow.pyspark.enabled", "true")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")
    return spark


def raw_path(data_dir, name):
    """Return the raw file path, accepting both the nested and flat layouts."""
    data_dir = Path(data_dir)
    nested = data_dir / name / name
    if nested.is_file():
        return nested
    flat = data_dir / name
    if flat.is_file():
        return flat
    raise FileNotFoundError(
        f"Dataset file '{name}' not found under {data_dir}. See Data/README.md."
    )


def read_raw(spark, data_dir):
    """Read the two raw Yoochoose .dat files with explicit schemas."""
    clicks = spark.read.csv(str(raw_path(data_dir, "yoochoose-clicks.dat")), schema=CLICK_SCHEMA)
    buys = spark.read.csv(str(raw_path(data_dir, "yoochoose-buys.dat")), schema=BUY_SCHEMA)
    return clicks, buys


def clean_clicks(df):
    """De-duplicate, parse timestamps, drop invalid keys and normalise category."""
    return (
        df.dropDuplicates()
        .withColumn("timestamp", F.to_timestamp("timestamp"))
        .withColumn(
            "category",
            F.when(
                F.col("category").isNull() | (F.trim("category") == ""), F.lit("0")
            ).otherwise(F.trim("category")),
        )
        .dropna(subset=["session_id", "timestamp", "item_id"])
        .filter((F.col("session_id") > 0) & (F.col("item_id") > 0))
    )


def clean_buys(df):
    """De-duplicate, parse timestamps and keep non-negative prices/quantities.

    price = 0 or quantity = 0 means "not recorded", so these rows are kept.
    """
    return (
        df.dropDuplicates()
        .withColumn("timestamp", F.to_timestamp("timestamp"))
        .dropna(subset=["session_id", "timestamp", "item_id"])
        .filter((F.col("session_id") > 0) & (F.col("item_id") > 0))
        .filter((F.col("price") >= 0) & (F.col("quantity") >= 0))
    )


def load_data(spark, data_dir):
    """Read and clean the two raw Yoochoose files."""
    clicks_raw, buys_raw = read_raw(spark, data_dir)
    return clean_clicks(clicks_raw), clean_buys(buys_raw)


# ---------------------------------------------------------------------------
# Dataset acquisition (shared by the master and member notebooks)
# ---------------------------------------------------------------------------
# Published checksums for the Zenodo record 10.5281/zenodo.7412233.
# ``zip_md5`` verifies the downloaded archive; ``dat_bytes`` verifies the
# extracted file. See Data/README.md for the SHA-256 of the .dat files.
ZENODO_FILES = {
    "yoochoose-clicks.dat": {
        "url": "https://zenodo.org/records/7412233/files/yoochoose-clicks.dat.zip?download=1",
        "zip_md5": "39edd06da5910dd0d156eaab9b963a99",
        "dat_bytes": 1_486_798_186,
    },
    "yoochoose-buys.dat": {
        "url": "https://zenodo.org/records/7412233/files/yoochoose-buys.dat.zip?download=1",
        "zip_md5": "b50b2e9f505ca3854de504f4e6fe96e9",
        "dat_bytes": 55_583_744,
    },
}


def _md5(path):
    import hashlib

    digest = hashlib.md5()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def acquire_dataset(data_dir="Data", max_attempts=3):
    """Locate, download and extract the raw YOOCHOOSE files.

    In Google Colab the files are downloaded from the public Zenodo mirror
    (with a manual-upload fallback). Locally the files must already exist under
    ``data_dir``; any ``*.zip`` archives found there are extracted first.
    ``USE_LOCAL_DATA=1`` forces the local path even inside Colab.

    Downloads are skipped when a valid ``.dat`` already exists, retried on
    failure, and verified against the published Zenodo MD5/SHA checksums.
    Returns ``(clicks_path, buys_path)``.
    """
    import sys
    import time

    data_dir = Path(data_dir)
    data_dir.mkdir(exist_ok=True)
    in_colab = "google.colab" in sys.modules
    use_local = os.environ.get("USE_LOCAL_DATA", "0") == "1"

    def find(name):
        for candidate in (data_dir / name / name, data_dir / name):
            if candidate.is_file():
                return candidate
        matches = list(data_dir.rglob(name))
        return matches[0] if matches else None

    def valid(name):
        path = find(name)
        return path is not None and path.stat().st_size == ZENODO_FILES[name]["dat_bytes"]

    def extract_zips():
        for archive in sorted(data_dir.glob("*.zip")):
            print("Extracting", archive.name, flush=True)
            try:
                with zipfile.ZipFile(archive) as bundle:
                    bundle.extractall(data_dir / archive.stem)
            except zipfile.BadZipFile as error:
                print(f"  corrupt archive {archive.name}: {error} — re-downloading")
                archive.unlink()
                return False
            archive.unlink()
        return True

    def download(name):
        spec = ZENODO_FILES[name]
        archive = data_dir / f"{name}.zip"
        for attempt in range(1, max_attempts + 1):
            try:
                if archive.exists():
                    archive.unlink()  # remove any partial download
                print(f"Downloading {name} (attempt {attempt}/{max_attempts}) ...",
                      flush=True)
                urllib.request.urlretrieve(spec["url"], archive)
                digest = _md5(archive)
                if digest != spec["zip_md5"]:
                    raise IOError(f"checksum mismatch: {digest} != {spec['zip_md5']}")
                print(f"  verified MD5 {digest}", flush=True)
                return True
            except Exception as error:
                print(f"  attempt {attempt} failed: {error}", flush=True)
                if archive.exists():
                    archive.unlink()
                if attempt < max_attempts:
                    time.sleep(5 * attempt)
        return False

    clicks_path = find("yoochoose-clicks.dat")
    buys_path = find("yoochoose-buys.dat")

    if use_local or not in_colab:
        extract_zips()
    elif not (valid("yoochoose-clicks.dat") and valid("yoochoose-buys.dat")):
        ok = all(
            download(name)
            for name in ZENODO_FILES
            if not valid(name)
        )
        extract_zips()
        if not ok or not (
            valid("yoochoose-clicks.dat") and valid("yoochoose-buys.dat")
        ):
            # Automatic acquisition failed: offer the manual upload fallback.
            if "google.colab" not in sys.modules:
                raise RuntimeError(
                    "Dataset download failed. Place yoochoose-clicks.dat and "
                    "yoochoose-buys.dat under Data/ (see Data/README.md)."
                )
            from google.colab import files

            print("Automatic download failed. Upload the two .dat files manually.")
            uploaded = files.upload()
            for name, payload in uploaded.items():
                (data_dir / Path(name).name).write_bytes(payload)
            extract_zips()

    clicks_path = find("yoochoose-clicks.dat")
    buys_path = find("yoochoose-buys.dat")
    for name, path in (
        ("yoochoose-clicks.dat", clicks_path),
        ("yoochoose-buys.dat", buys_path),
    ):
        if path is None or path.stat().st_size != ZENODO_FILES[name]["dat_bytes"]:
            raise FileNotFoundError(
                f"Dataset file '{name}' is missing or has an unexpected size "
                f"(expected {ZENODO_FILES[name]['dat_bytes']:,} bytes). "
                "See Data/README.md for the download source and checksums."
            )
    print("Clicks:", clicks_path, f"({clicks_path.stat().st_size / 2**20:.0f} MB)")
    print("Buys:  ", buys_path, f"({buys_path.stat().st_size / 2**20:.0f} MB)")
    return clicks_path, buys_path


# ---------------------------------------------------------------------------
# Small output helper
# ---------------------------------------------------------------------------
def write_csv(df, results_dir, name):
    """Collect a (small) Spark DataFrame to pandas and write one CSV file."""
    results_dir = Path(results_dir)
    results_dir.mkdir(parents=True, exist_ok=True)
    df.toPandas().to_csv(results_dir / name, index=False)
    print(f"  saved {name}", flush=True)


# ---------------------------------------------------------------------------
# Clickstream statistics, conversion and category summary
# ---------------------------------------------------------------------------
def build_click_flags(clicks, buys):
    """Return one row per click with a 0/1 ``bought`` flag for its item.

    The (session, item) purchase pairs are de-duplicated before the left join so
    that a click is never duplicated by repeated purchases.
    """
    bought_pairs = (
        buys.select("session_id", "item_id")
        .distinct()
        .withColumn("bought", F.lit(1))
    )
    return (
        clicks.join(bought_pairs, ["session_id", "item_id"], "left")
        .fillna({"bought": 0})
        .withColumn("bought", F.col("bought").cast("int"))
        .select("session_id", "timestamp", "item_id", "category", "bought")
    )


def build_sessions(click_flags):
    """Aggregate the flagged clickstream to one row per session.

    Returns a persisted DataFrame with the four behavioural features used by
    the purchase analysis and the conversion model.
    """
    return (
        click_flags.groupBy("session_id")
        .agg(
            F.count("*").alias("total_clicks"),
            F.countDistinct("item_id").alias("unique_items_clicked"),
            F.countDistinct("category").alias("unique_categories_clicked"),
            F.min("timestamp").alias("session_start_ts"),
            F.max("timestamp").alias("session_end_ts"),
            F.max("bought").alias("converted"),
        )
        .withColumn(
            "session_duration_sec",
            F.unix_timestamp("session_end_ts") - F.unix_timestamp("session_start_ts"),
        )
        .withColumn("converted", F.col("converted").cast("int"))
        .persist(StorageLevel.DISK_ONLY)
    )


def click_statistics(clicks, buys, results_dir, flags=None):
    """Compute traffic, session, conversion, category and item statistics.

    ``flags`` lets a caller (the Colab notebook) reuse an already computed
    ``build_click_flags`` DataFrame instead of joining the data a second time.
    """
    total_clicks = clicks.count()
    unique_sessions = clicks.select("session_id").distinct().count()
    unique_items = clicks.select("item_id").distinct().count()
    print(
        f"Clicks: {total_clicks:,} rows | {unique_sessions:,} sessions | "
        f"{unique_items:,} items",
        flush=True,
    )

    if flags is not None and flags.is_cached:
        click_flags = flags
    else:
        click_flags = (
            flags if flags is not None else build_click_flags(clicks, buys)
        ).persist(StorageLevel.DISK_ONLY)

    sessions = build_sessions(click_flags)

    stats = sessions.agg(
        F.count("*").alias("sessions"),
        F.avg("total_clicks").alias("avg_clicks"),
        F.percentile_approx("total_clicks", 0.5).alias("median_clicks"),
        F.avg((F.col("total_clicks") == 1).cast("int")).alias("single_click_rate"),
        F.avg("session_duration_sec").alias("avg_duration_sec"),
        F.percentile_approx("session_duration_sec", 0.5).alias("median_duration_sec"),
        F.avg("converted").alias("conversion_rate"),
    ).first()
    click_conversion = click_flags.agg(F.avg("bought")).first()[0]

    daily = click_flags.groupBy(F.to_date("timestamp").alias("date")).count().orderBy("date")
    hourly = (
        click_flags.groupBy(F.hour("timestamp").alias("hour")).count().orderBy("hour")
    )
    top_items = (
        click_flags.groupBy("item_id")
        .count()
        .orderBy(F.desc("count"))
        .limit(50)
    )
    category = (
        click_flags.groupBy("category")
        .agg(
            F.count("*").alias("total_clicks"),
            F.countDistinct("session_id").alias("unique_sessions"),
            F.sum("bought").alias("converted_clicks"),
            F.round(F.avg("bought") * 100, 3).alias("click_conversion_rate_pct"),
        )
        .orderBy(F.desc("total_clicks"))
        .limit(50)
    )

    write_csv(daily, results_dir, "daily_clicks.csv")
    write_csv(hourly, results_dir, "clicks_by_hour.csv")
    write_csv(top_items, results_dir, "top_items.csv")
    write_csv(category, results_dir, "category_summary.csv")

    return {
        "total_clicks": total_clicks,
        "unique_sessions": unique_sessions,
        "unique_items": unique_items,
        "click_flags": click_flags,
        "sessions": sessions,
        "click_stats": stats.asDict(),
        "click_conversion": click_conversion,
    }


# ---------------------------------------------------------------------------
# Purchase behaviour
# ---------------------------------------------------------------------------
def purchase_statistics(buys, sessions, results_dir):
    """Purchase overview, time patterns, basket composition and conversion depth."""
    buys = buys if buys.is_cached else buys.persist(StorageLevel.DISK_ONLY)

    overview = buys.agg(
        F.count("*").alias("buy_events"),
        F.countDistinct("session_id").alias("transactions"),
        F.countDistinct("item_id").alias("unique_items_bought"),
        F.round(F.avg((F.col("price") == 0).cast("int")) * 100, 1).alias(
            "pct_price_missing"
        ),
        F.min("timestamp").alias("first_purchase"),
        F.max("timestamp").alias("last_purchase"),
    ).first().asDict()

    by_month = (
        buys.groupBy(F.date_format("timestamp", "yyyy-MM").alias("month"))
        .agg(F.countDistinct("session_id").alias("transactions"))
        .orderBy("month")
    )
    by_hour = (
        buys.groupBy(F.hour("timestamp").alias("hour"))
        .agg(F.countDistinct("session_id").alias("transactions"))
        .orderBy("hour")
    )

    basket = buys.groupBy("session_id").agg(
        F.countDistinct("item_id").alias("unique_items")
    )
    basket_stats = basket.agg(
        F.avg("unique_items").alias("mean"),
        F.percentile_approx("unique_items", 0.5).alias("median"),
        F.max("unique_items").alias("max"),
        F.avg((F.col("unique_items") == 1).cast("int")).alias("single_item_share"),
    ).first().asDict()

    buy_vs_nobuy = (
        sessions.groupBy("converted")
        .agg(
            F.count("*").alias("sessions"),
            F.round(F.avg("total_clicks"), 2).alias("avg_clicks"),
            F.percentile_approx("total_clicks", 0.5).alias("median_clicks"),
            F.round(F.avg("unique_items_clicked"), 2).alias("avg_viewed_items"),
            F.round(
                F.percentile_approx("session_duration_sec", 0.5) / 60, 2
            ).alias("median_duration_min"),
        )
        .orderBy(F.desc("converted"))
    )
    buy_vs_nobuy = buy_vs_nobuy.withColumn(
        "session_type", F.when(F.col("converted") == 1, "Buy").otherwise("No buy")
    ).select("session_type", "sessions", "avg_clicks", "median_clicks",
             "avg_viewed_items", "median_duration_min")

    bucketed = sessions.withColumn(
        "clicks_bucket",
        F.when(F.col("total_clicks") == 1, "1")
        .when(F.col("total_clicks") == 2, "2")
        .when(F.col("total_clicks") <= 5, "3-5")
        .when(F.col("total_clicks") <= 10, "6-10")
        .when(F.col("total_clicks") <= 20, "11-20")
        .otherwise("21+"),
    ).withColumn(
        "bucket_order",
        F.when(F.col("total_clicks") == 1, 1)
        .when(F.col("total_clicks") == 2, 2)
        .when(F.col("total_clicks") <= 5, 3)
        .when(F.col("total_clicks") <= 10, 4)
        .when(F.col("total_clicks") <= 20, 5)
        .otherwise(6),
    )
    buy_rate_by_clicks = (
        bucketed.groupBy("clicks_bucket", "bucket_order")
        .agg(
            F.count("*").alias("sessions"),
            F.round(F.avg("converted") * 100, 2).alias("buy_rate_pct"),
        )
        .orderBy("bucket_order")
        .select("clicks_bucket", "sessions", "buy_rate_pct")
    )

    first_buy = buys.groupBy("session_id").agg(
        F.min("timestamp").alias("first_buy_ts")
    )
    time_to_buy = (
        sessions.filter(F.col("converted") == 1)
        .join(first_buy, "session_id")
        .withColumn(
            "minutes",
            (
                F.unix_timestamp("first_buy_ts")
                - F.unix_timestamp("session_start_ts")
            )
            / 60,
        )
        .filter(F.col("minutes") >= 0)
        .agg(
            F.round(F.percentile_approx("minutes", 0.5), 2).alias(
                "median_minutes_to_first_buy"
            ),
            F.round(F.avg("minutes"), 2).alias("mean_minutes_to_first_buy"),
        )
        .first()
        .asDict()
    )

    write_csv(by_month, results_dir, "purchases_by_month.csv")
    write_csv(by_hour, results_dir, "purchases_by_hour.csv")
    write_csv(buy_vs_nobuy, results_dir, "buy_vs_nobuy.csv")
    write_csv(buy_rate_by_clicks, results_dir, "buy_rate_by_clicks.csv")

    pd.DataFrame([basket_stats]).to_csv(
        Path(results_dir) / "basket_stats.csv", index=False
    )
    print("  saved purchase outputs", flush=True)

    return {
        "overview": overview,
        "basket_stats": basket_stats,
        "time_to_buy": time_to_buy,
        "by_month": by_month,
        "by_hour": by_hour,
        "buy_vs_nobuy": buy_vs_nobuy,
        "buy_rate_by_clicks": buy_rate_by_clicks,
    }


# ---------------------------------------------------------------------------
# Evaluation: correlation and high-traffic / low-conversion items
# ---------------------------------------------------------------------------
def click_purchase_correlation(clicks, buys, results_dir):
    """Pearson and Spearman correlation between item views and purchases."""
    item_clicks = clicks.groupBy("item_id").agg(F.count("*").alias("clicks"))
    item_buys = buys.groupBy("item_id").agg(F.count("*").alias("purchases"))
    items = (
        item_clicks.join(item_buys, "item_id", "outer")
        .fillna(0)
        .select("clicks", "purchases")
    )
    vector = VectorAssembler(
        inputCols=["clicks", "purchases"], outputCol="features"
    ).transform(items).select("features")
    rows = []
    for method in ("pearson", "spearman"):
        coefficient = Correlation.corr(vector, "features", method).first()[0][0, 1]
        rows.append({"method": method, "coefficient": round(float(coefficient), 4)})
    result = pd.DataFrame(rows)
    result.to_csv(Path(results_dir) / "click_purchase_correlation.csv", index=False)
    print("  saved click_purchase_correlation.csv", flush=True)
    return result


def weak_items(click_flags, results_dir, min_views=100, limit=20):
    """Find high-traffic items whose conversion is below their category baseline.

    Uses the Wilson 95% upper bound to avoid flagging items simply because
    they have few views.
    """
    item_stats = click_flags.groupBy("item_id").agg(
        F.count("*").alias("views"), F.sum("bought").alias("buys")
    )
    category_counts = click_flags.groupBy("item_id", "category").count()
    window = Window.partitionBy("item_id").orderBy(F.desc("count"), "category")
    item_category = (
        category_counts.withColumn("rank", F.row_number().over(window))
        .filter(F.col("rank") == 1)
        .select("item_id", "category")
    )
    products = item_stats.join(item_category, "item_id", "left").fillna(
        {"category": "unknown"}
    )
    baseline = products.groupBy("category").agg(
        (F.sum("buys") / F.sum("views")).alias("category_conversion")
    )
    p90 = products.agg(F.percentile_approx("views", 0.9)).first()[0] or 0
    threshold = max(float(p90), float(min_views))

    n = F.col("views")
    p = F.col("buys") / F.col("views")
    z = 1.96
    upper = (
        p + z * z / (2 * n) + z * F.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    ) / (1 + z * z / n)

    result = (
        products.join(baseline, "category")
        .withColumn("item_conversion_rate", p)
        .withColumn("wilson_upper", upper)
        .filter((n >= threshold) & (F.col("wilson_upper") < F.col("category_conversion")))
        .withColumn(
            "missed_sales", n * F.col("category_conversion") - F.col("buys")
        )
        .orderBy(F.desc("missed_sales"))
        .select(
            "item_id",
            "category",
            "views",
            "buys",
            F.round("item_conversion_rate", 4).alias("item_conversion_rate"),
            F.round("category_conversion", 4).alias("category_conversion"),
            F.round("wilson_upper", 4).alias("wilson_upper"),
            F.round("missed_sales", 1).alias("missed_sales"),
        )
        .limit(limit)
    )
    write_csv(result, results_dir, "weak_items.csv")
    return result


# ---------------------------------------------------------------------------
# Machine learning: session purchase prediction
# ---------------------------------------------------------------------------
def train_conversion_model(sessions, results_dir, sample_limit=1_000_000, seed=42):
    """Train and evaluate a logistic-regression session conversion model.

    The model predicts whether a session ends with a purchase from four simple
    behavioural features. A deterministic sample (ordered by a hash of the session
    ID) keeps the Colab run fast and the metrics reproducible; the evaluation uses a
    held-out random test split.
    """
    data = sessions.select(*MODEL_FEATURES, F.col("converted").alias("label")).dropna()
    total = data.count()
    if sample_limit and total > sample_limit:
        data = data.orderBy(F.hash("session_id")).limit(sample_limit)
    print(f"  model rows: {data.count():,} (from {total:,} sessions)", flush=True)

    assembler = VectorAssembler(inputCols=MODEL_FEATURES, outputCol="features")
    data = assembler.transform(data).select("features", "label")
    train, test = data.randomSplit([0.8, 0.2], seed=seed)

    # Purchases are rare (~5%); balanced instance weights stop the model from
    # collapsing to the majority class. AUC is threshold-independent, while
    # precision/recall/F1 below are computed at the default 0.5 threshold.
    train_positive_rate = train.agg(F.avg("label")).first()[0] or 0.0
    if 0.0 < train_positive_rate < 1.0:
        train = train.withColumn(
            "class_weight",
            F.when(F.col("label") == 1, 1 / (2 * train_positive_rate)).otherwise(
                1 / (2 * (1 - train_positive_rate))
            ),
        )
        model = LogisticRegression(
            maxIter=50, regParam=0.01, weightCol="class_weight"
        ).fit(train)
    else:
        model = LogisticRegression(maxIter=50, regParam=0.01).fit(train)
    predictions = model.transform(test)

    auc = BinaryClassificationEvaluator(
        labelCol="label", rawPredictionCol="rawPrediction", metricName="areaUnderROC"
    ).evaluate(predictions)

    def metric(name):
        return MulticlassClassificationEvaluator(
            labelCol="label",
            predictionCol="prediction",
            metricName=name,
            metricLabel=1.0,  # precision/recall/F1 for the purchase class
        ).evaluate(predictions)

    test_rows = test.count()
    positives = test.filter(F.col("label") == 1).count()
    positive_rate = positives / test_rows if test_rows else 0.0
    rows = [
        {"metric": "model", "value": "LogisticRegression"},
        {"metric": "features", "value": ", ".join(MODEL_FEATURES)},
        {"metric": "class_weighting", "value": "balanced instance weights"},
        {"metric": "decision_threshold", "value": 0.5},
        {"metric": "train_rows", "value": train.count()},
        {"metric": "test_rows", "value": test_rows},
        {"metric": "test_positive_rate", "value": round(positive_rate, 4)},
        {"metric": "majority_baseline_accuracy", "value": round(1 - positive_rate, 4)},
        {"metric": "precision_recall_scope", "value": "purchase class (label = 1)"},
        {"metric": "auc_roc", "value": round(float(auc), 4)},
        {"metric": "accuracy", "value": round(metric("accuracy"), 4)},
        {"metric": "precision", "value": round(metric("precisionByLabel"), 4)},
        {"metric": "recall", "value": round(metric("recallByLabel"), 4)},
        {"metric": "f1", "value": round(metric("fMeasureByLabel"), 4)},
    ]
    metrics = pd.DataFrame(rows)
    metrics.to_csv(Path(results_dir) / "model_metrics.csv", index=False)
    print(f"  model AUC: {auc:.4f}", flush=True)
    return metrics


# ---------------------------------------------------------------------------
# KPI table used by the dashboard
# ---------------------------------------------------------------------------
def build_kpis(click_art, purchase_art, metrics, correlation, results_dir):
    stats = click_art["click_stats"]
    overview = purchase_art["overview"]
    time_to_buy = purchase_art["time_to_buy"]
    metric_map = dict(zip(metrics["metric"], metrics["value"]))
    corr_map = dict(zip(correlation["method"], correlation["coefficient"]))
    by_month = purchase_art["by_month"].toPandas()
    by_hour = purchase_art["by_hour"].toPandas()

    rows = [
        ("Total clicks", click_art["total_clicks"]),
        ("Unique sessions", click_art["unique_sessions"]),
        ("Unique items", click_art["unique_items"]),
        ("Average clicks per session", round(float(stats["avg_clicks"] or 0), 2)),
        ("Median clicks per session", float(stats["median_clicks"] or 0)),
        (
            "Median session duration (min)",
            round(float(stats["median_duration_sec"] or 0) / 60, 2),
        ),
        (
            "Session conversion rate (%)",
            round(float(stats["conversion_rate"] or 0) * 100, 2),
        ),
        (
            "Clicked-item conversion rate (%)",
            round(float(click_art["click_conversion"] or 0) * 100, 2),
        ),
        ("Buy events", int(overview["buy_events"])),
        ("Transactions", int(overview["transactions"])),
        ("Unique items bought", int(overview["unique_items_bought"])),
        (
            "Median time to first purchase (min)",
            float(time_to_buy["median_minutes_to_first_buy"] or 0),
        ),
        (
            "Busiest purchase month",
            str(by_month.loc[by_month["transactions"].idxmax(), "month"])
            if not by_month.empty
            else "n/a",
        ),
        (
            "Busiest purchase hour (UTC)",
            int(by_hour.loc[by_hour["transactions"].idxmax(), "hour"])
            if not by_hour.empty
            else -1,
        ),
        ("Model AUC", float(metric_map.get("auc_roc", 0) or 0)),
        ("Model F1", float(metric_map.get("f1", 0) or 0)),
        ("Pearson clicks/purchases", float(corr_map.get("pearson", 0) or 0)),
        ("Spearman clicks/purchases", float(corr_map.get("spearman", 0) or 0)),
    ]
    kpis = pd.DataFrame(rows, columns=["metric", "value"])
    kpis.to_csv(Path(results_dir) / "kpis.csv", index=False)
    print("  saved kpis.csv", flush=True)
    return kpis


# ---------------------------------------------------------------------------
# Orchestration
# ---------------------------------------------------------------------------
def run_analysis(clicks, buys, results_dir, model_sample_limit=1_000_000):
    """Run the complete analysis on already-cleaned Spark DataFrames."""
    results_dir = Path(results_dir)
    results_dir.mkdir(parents=True, exist_ok=True)
    clicks = clicks if clicks.is_cached else clicks.persist(StorageLevel.DISK_ONLY)
    buys = buys if buys.is_cached else buys.persist(StorageLevel.DISK_ONLY)

    clicks_art = click_statistics(clicks, buys, results_dir)
    purchase_art = purchase_statistics(
        buys, clicks_art["sessions"], results_dir
    )
    correlation = click_purchase_correlation(clicks, buys, results_dir)
    weak = weak_items(clicks_art["click_flags"], results_dir)
    metrics = train_conversion_model(
        clicks_art["sessions"], results_dir, sample_limit=model_sample_limit
    )
    kpis = build_kpis(clicks_art, purchase_art, metrics, correlation, results_dir)

    artifacts = {
        **clicks_art,
        **purchase_art,
        "correlation": correlation,
        "weak_items": weak,
        "metrics": metrics,
        "kpis": kpis,
    }
    clicks.unpersist()
    buys.unpersist()
    return artifacts


def run_pipeline(
    data_dir="Data",
    results_dir="results",
    sample_rows=None,
    model_sample_limit=1_000_000,
    spark=None,
    driver_memory="4g",
):
    """High-level entry point used by the CLI and the Colab notebook."""
    own_spark = spark is None
    spark = spark or get_spark(driver_memory=driver_memory)
    clicks, buys = load_data(spark, data_dir)
    if sample_rows:
        clicks = clicks.limit(sample_rows)
        buys = buys.limit(sample_rows)
    print("Data source: raw .dat files", flush=True)
    artifacts = run_analysis(
        clicks, buys, results_dir, model_sample_limit=model_sample_limit
    )
    if own_spark:
        spark.stop()
    return artifacts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", default="Data")
    parser.add_argument("--results-dir", default="results")
    parser.add_argument(
        "--sample-rows",
        type=int,
        default=None,
        help="optional row limit per dataset, useful for a quick test",
    )
    parser.add_argument(
        "--model-sample",
        type=int,
        default=1_000_000,
        help="maximum sessions used to train the conversion model",
    )
    args = parser.parse_args()

    run_pipeline(
        data_dir=args.data_dir,
        results_dir=args.results_dir,
        sample_rows=args.sample_rows,
        model_sample_limit=args.model_sample,
    )


if __name__ == "__main__":
    main()
