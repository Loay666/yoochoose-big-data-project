"""Member 5 - Project-Specific Analysis & Evaluation (YOOCHOOSE, PySpark).

Run:
  spark-submit member5_analysis.py --clicks yoochoose-clicks.dat --buys yoochoose-buys.dat

Without --buys only the click statistics are produced, because conversion,
revenue and click/purchase analysis need the purchase file.
"""
import argparse

from pyspark import StorageLevel
from pyspark.ml.feature import VectorAssembler
from pyspark.ml.stat import Correlation
from pyspark.sql import SparkSession, Window, functions as F

CLICK_SCHEMA = "session_id LONG, ts TIMESTAMP, item_id LONG, category STRING"
BUY_SCHEMA = "session_id LONG, ts TIMESTAMP, item_id LONG, price LONG, quantity INT"
KEY = ["session_id", "item_id"]


def load(spark, path, schema, name):
    raw = spark.read.csv(path, schema=schema)
    clean = (raw.dropna(subset=["session_id", "ts", "item_id"])
             .dropDuplicates()
             .persist(StorageLevel.DISK_ONLY))
    before, after = raw.count(), clean.count()
    print(f"{name}: {before:,} rows read, {before - after:,} removed, {after:,} kept")
    return clean


def save(df, out, name):
    df.coalesce(1).write.mode("overwrite").csv(f"{out}/{name}", header=True)


def click_statistics(clicks, out):
    sessions = clicks.groupBy("session_id").agg(
        F.count("*").alias("clicks"),
        (F.max("ts").cast("double") - F.min("ts").cast("double")).alias("seconds"))
    s = sessions.agg(
        F.count("*").alias("sessions"),
        F.avg("clicks").alias("avg_clicks"),
        F.percentile_approx("clicks", 0.5).alias("median_clicks"),
        F.avg((F.col("clicks") == 1).cast("int")).alias("single_click_rate"),
        F.percentile_approx("seconds", 0.5).alias("median_seconds")).first()
    print(f"Sessions: {s.sessions:,}")
    print(f"Clicks per session: mean {s.avg_clicks:.2f}, median {s.median_clicks}")
    print(f"Single-click sessions: {s.single_click_rate:.2%}")
    print(f"Median session duration: {s.median_seconds:.0f} s")

    save(clicks.groupBy("item_id").count().orderBy(F.desc("count")).limit(100),
         out, "top_items")
    save(clicks.groupBy(F.hour("ts").alias("hour")).count().orderBy("hour"),
         out, "clicks_by_hour")
    save(clicks.groupBy(F.to_date("ts").alias("day")).count().orderBy("day"),
         out, "clicks_by_day")


def item_categories(clicks):
    """One category group per item: its most frequent known value."""
    c = F.col("category")
    group = (F.when(c == "S", "special_offer")
             .when(c.isin([str(i) for i in range(1, 13)]), F.concat(F.lit("cat_"), c))
             .when(c != "0", "brand"))
    counts = (clicks.withColumn("cat", group).filter("cat IS NOT NULL")
              .groupBy("item_id", "cat").count())
    w = Window.partitionBy("item_id").orderBy(F.desc("count"), "cat")
    return (counts.withColumn("r", F.row_number().over(w))
            .filter("r = 1").select("item_id", "cat"))


def purchase_analysis(spark, clicks, buys, out, min_views):
    # One row per (session, clicked item); bought = 1 if also purchased there.
    bought_pairs = buys.select(*KEY).distinct()
    pairs = (clicks.select(*KEY).distinct()
             .join(bought_pairs.withColumn("bought", F.lit(1)), KEY, "left")
             .fillna({"bought": 0})
             .persist(StorageLevel.DISK_ONLY))

    # 1) Conversion rate
    sessions = pairs.groupBy("session_id").agg(F.max("bought").alias("bought"))
    total, converted, session_cr = sessions.agg(
        F.count("*"), F.sum("bought"), F.avg("bought")).first()
    item_cr = pairs.agg(F.avg("bought")).first()[0]
    print(f"\nSession conversion rate: {session_cr:.2%} ({converted:,} / {total:,})")
    print(f"Clicked-item conversion rate: {item_cr:.2%}")

    # 2) Clicks vs purchases
    items = (clicks.groupBy("item_id").agg(F.count("*").alias("clicks"))
             .join(buys.groupBy("item_id").agg(F.count("*").alias("purchases")),
                   "item_id", "left")
             .fillna({"purchases": 0}))
    vec = VectorAssembler(inputCols=["clicks", "purchases"],
                          outputCol="v").transform(items).select("v")
    for method in ("pearson", "spearman"):
        r = Correlation.corr(vec, "v", method).first()[0][0, 1]
        print(f"{method.title()} correlation (clicks, purchases): {r:.3f}")

    # 3) Many clicks, few purchases (compared within the same category)
    prod = (pairs.groupBy("item_id")
            .agg(F.count("*").alias("views"), F.sum("bought").alias("buys"))
            .join(item_categories(clicks), "item_id", "left")
            .fillna({"cat": "unknown"}))
    baseline = prod.groupBy("cat").agg(
        (F.sum("buys") / F.sum("views")).alias("cat_cr"))
    p90 = prod.agg(F.percentile_approx("views", 0.9)).first()[0]
    threshold = max(p90, min_views)
    z, n, p = 1.96, F.col("views"), F.col("buys") / F.col("views")
    upper = ((p + z * z / (2 * n)
              + z * F.sqrt(p * (1 - p) / n + z * z / (4 * n * n)))
             / (1 + z * z / n))  # Wilson 95% upper bound
    weak = (prod.join(baseline, "cat")
            .withColumn("cr", p)
            .withColumn("cr_upper", upper)
            .filter((n >= threshold) & (F.col("cr_upper") < F.col("cat_cr")))
            .withColumn("missed_sales", n * F.col("cat_cr") - F.col("buys"))
            .orderBy(F.desc("missed_sales")))
    print(f"High-click, low-purchase items (views >= {threshold}): {weak.count():,}")
    weak.show(20, truncate=False)
    save(weak, out, "weak_items")

    # 4) KPIs. Price or quantity can be 0 (unknown), so revenue is a lower bound.
    priced = buys.withColumn("value", F.col("price") * F.col("quantity"))
    revenue, paid_sessions, zero_share = priced.agg(
        F.sum("value"),
        F.countDistinct(F.when(F.col("value") > 0, F.col("session_id"))),
        F.avg((F.coalesce("value", F.lit(0)) == 0).cast("int"))).first()
    print(f"Purchase rows with no price/quantity: {zero_share:.2%}")
    if paid_sessions:
        print(f"Revenue (price units): {revenue:,}")
        print(f"Average order value: {revenue / paid_sessions:,.2f}")
        print(f"Revenue per session: {revenue / total:,.2f}")

    # 5) Validation: recompute with Spark SQL and compare
    clicks.createOrReplaceTempView("clicks")
    buys.createOrReplaceTempView("buys")
    sql_cr = spark.sql("""
        SELECT COUNT(DISTINCT b.session_id) / COUNT(DISTINCT c.session_id)
        FROM clicks c LEFT JOIN buys b
          ON c.session_id = b.session_id AND c.item_id = b.item_id
    """).first()[0]
    assert abs(sql_cr - session_cr) < 1e-9, "PySpark and SQL results differ"
    assert 0 <= session_cr <= 1
    orphans = bought_pairs.join(clicks, KEY, "left_anti").count()
    print(f"Validation passed. Purchased pairs with no click: {orphans:,}")

    weekly = (clicks.groupBy("session_id")
              .agg(F.date_trunc("week", F.min("ts")).alias("week"))
              .join(sessions, "session_id")
              .groupBy("week")
              .agg(F.count("*").alias("sessions"),
                   F.avg("bought").alias("conversion_rate"))
              .orderBy("week"))
    weekly.show(30, truncate=False)
    save(weekly, out, "weekly_conversion")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--clicks", required=True)
    ap.add_argument("--buys")
    ap.add_argument("--out", default="results")
    ap.add_argument("--min-views", type=int, default=100)
    args = ap.parse_args()

    spark = (SparkSession.builder.appName("member5_evaluation")
             .config("spark.sql.session.timeZone", "UTC")
             .config("spark.sql.shuffle.partitions", "64")
             .config("spark.ui.showConsoleProgress", "false")
             .getOrCreate())
    spark.sparkContext.setLogLevel("ERROR")

    clicks = load(spark, args.clicks, CLICK_SCHEMA, "clicks")
    click_statistics(clicks, args.out)
    if args.buys:
        buys = load(spark, args.buys, BUY_SCHEMA, "buys")
        purchase_analysis(spark, clicks, buys, args.out, args.min_views)
    else:
        print("\nNo --buys file: conversion, KPIs and purchase analysis skipped.")
    spark.stop()


if __name__ == "__main__":
    main()
