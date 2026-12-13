"""Interactive one-page dashboard for the Yoochoose project (M6).

The dashboard is deliberately read-only: it loads the CSV files produced by
``src/pipeline.py`` (or by ``Project_Analysis.ipynb`` in Google Colab) and never
re-runs Spark. Run it from the repository root with::

    streamlit run dashboard/app.py

Set ``YOOCHOOSE_RESULTS_DIR`` to point at another results folder.
"""

from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

REPO_ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = Path(os.environ.get("YOOCHOOSE_RESULTS_DIR", REPO_ROOT / "results"))

st.set_page_config(
    page_title="Yoochoose Clickstream Dashboard",
    page_icon="🛒",
    layout="wide",
)

FILES = [
    "kpis.csv",
    "daily_clicks.csv",
    "clicks_by_hour.csv",
    "top_items.csv",
    "category_summary.csv",
    "buy_rate_by_clicks.csv",
    "buy_vs_nobuy.csv",
    "purchases_by_month.csv",
    "purchases_by_hour.csv",
    "purchases_by_weekday.csv",
    "top_purchased_items.csv",
    "basket_size_distribution.csv",
    "basket_stats.csv",
    "purchase_overview.csv",
    "time_to_buy.csv",
    "click_purchase_correlation.csv",
    "weak_items.csv",
    "model_metrics.csv",
]


@st.cache_data(show_spinner=False)
def load_results(results_dir: str, signature: tuple) -> dict[str, pd.DataFrame]:
    """Read every available result CSV once per change of the directory contents."""
    del signature  # only used to invalidate the cache
    data: dict[str, pd.DataFrame] = {}
    for name in FILES:
        path = Path(results_dir) / name
        if path.is_file():
            try:
                data[name] = pd.read_csv(path)
            except pd.errors.EmptyDataError:
                data[name] = pd.DataFrame()
    return data


def results_signature(results_dir: Path) -> tuple:
    return tuple(
        (name, (results_dir / name).stat().st_mtime)
        for name in FILES
        if (results_dir / name).is_file()
    )


def kpi(data: dict[str, pd.DataFrame], name: str):
    frame = data.get("kpis.csv")
    if frame is None or frame.empty:
        return None
    match = frame.loc[frame["metric"].astype(str) == name, "value"]
    return None if match.empty else match.iloc[0]


def as_float(value) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def fmt_int(value) -> str:
    number = as_float(value)
    return "—" if number is None else f"{int(number):,}"


def fmt_float(value, digits: int = 2) -> str:
    number = as_float(value)
    return "—" if number is None else f"{number:,.{digits}f}"


# ---------------------------------------------------------------------------
# Data and empty state
# ---------------------------------------------------------------------------
signature = results_signature(RESULTS_DIR)
data = load_results(str(RESULTS_DIR), signature)
missing = [name for name in FILES if name not in data]

st.title("🛒 Yoochoose Clickstream Dashboard")
st.caption(
    "YOOCHOOSE / RecSys Challenge 2015 dataset · CC BY-NC-ND 4.0 · "
    "results produced by the PySpark pipeline"
)

if not data:
    st.error(
        f"No result files found in `{RESULTS_DIR}`.\n\n"
        "Generate them first (local):\n\n"
        "```bash\npython -m src.pipeline --results-dir results\n```\n\n"
        "or run `Project_Analysis.ipynb` in Google Colab and copy the `results/` folder here."
    )
    st.stop()

if missing:
    with st.expander(f"ℹ️ {len(missing)} of {len(FILES)} result files are missing"):
        st.write(", ".join(f"`{name}`" for name in missing))

# ---------------------------------------------------------------------------
# KPI row
# ---------------------------------------------------------------------------
kpi_row_1 = st.columns(4)
kpi_row_1[0].metric("Total clicks", fmt_int(kpi(data, "Total clicks")))
kpi_row_1[1].metric("Unique sessions", fmt_int(kpi(data, "Unique sessions")))
kpi_row_1[2].metric("Unique items", fmt_int(kpi(data, "Unique items")))
kpi_row_1[3].metric(
    "Session conversion", f"{fmt_float(kpi(data, 'Session conversion rate (%)'))}%"
)

kpi_row_2 = st.columns(4)
kpi_row_2[0].metric("Buy events", fmt_int(kpi(data, "Buy events")))
kpi_row_2[1].metric(
    "Transactions", fmt_int(kpi(data, "Transactions"))
)
kpi_row_2[2].metric(
    "Median time to buy", f"{fmt_float(kpi(data, 'Median time to first purchase (min)'), 1)} min"
)
kpi_row_2[3].metric(
    "Model AUC / F1",
    f"{fmt_float(kpi(data, 'Model AUC'), 3)} / {fmt_float(kpi(data, 'Model F1'), 3)}",
)

st.divider()

# ---------------------------------------------------------------------------
# Filters (only those that make sense for the loaded tables)
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("Filters")
    st.caption(f"Results folder: `{RESULTS_DIR}`")

    top_n = st.slider("Top items to display", 5, 30, 15)

    hour_range = (0, 23)
    hourly = data.get("clicks_by_hour.csv")
    if hourly is not None and not hourly.empty:
        hour_range = st.slider(
            "Hours of day (UTC)", 0, 23, (0, 23), help="Filter the hourly traffic chart"
        )

    date_range = None
    daily = data.get("daily_clicks.csv")
    if daily is not None and not daily.empty and "date" in daily.columns:
        dates = pd.to_datetime(daily["date"], errors="coerce").dropna()
        if not dates.empty:
            low, high = dates.min().date(), dates.max().date()
            picked = st.date_input(
                "Date range", (low, high), min_value=low, max_value=high
            )
            if isinstance(picked, tuple) and len(picked) == 2:
                date_range = (pd.Timestamp(picked[0]), pd.Timestamp(picked[1]))

    session_type = st.radio(
        "Session type in findings", ["Both", "Buy", "No buy"], horizontal=True
    )

    categories = data.get("category_summary.csv")
    category_choice = "All"
    if categories is not None and not categories.empty and "category" in categories.columns:
        options = ["All"] + categories["category"].astype(str).head(30).tolist()
        category_choice = st.selectbox("Category", options)

# ---------------------------------------------------------------------------
# Charts
# ---------------------------------------------------------------------------
chart_left, chart_right = st.columns(2)

with chart_left:
    st.subheader("Daily traffic")
    if daily is not None and not daily.empty:
        daily = daily.copy()
        daily["date"] = pd.to_datetime(daily["date"], errors="coerce")
        if date_range:
            daily = daily[
                (daily["date"] >= date_range[0]) & (daily["date"] <= date_range[1])
            ]
        fig = px.line(daily, x="date", y="count", markers=False)
        fig.update_layout(
            xaxis_title="Date", yaxis_title="Clicks", margin=dict(l=10, r=10, t=10, b=10)
        )
        st.plotly_chart(fig, width="stretch")
    else:
        st.info("`daily_clicks.csv` is not available.")

with chart_right:
    st.subheader("Traffic by hour (UTC)")
    if hourly is not None and not hourly.empty:
        hourly = hourly[
            (hourly["hour"] >= hour_range[0]) & (hourly["hour"] <= hour_range[1])
        ]
        fig = px.bar(hourly, x="hour", y="count")
        fig.update_layout(
            xaxis_title="Hour", yaxis_title="Clicks", margin=dict(l=10, r=10, t=10, b=10)
        )
        st.plotly_chart(fig, width="stretch")
    else:
        st.info("`clicks_by_hour.csv` is not available.")

col_a, col_b = st.columns(2)

with col_a:
    st.subheader(f"Top {top_n} clicked items")
    items = data.get("top_items.csv")
    if items is not None and not items.empty:
        shown = items.nlargest(top_n, "count").sort_values("count")
        fig = px.bar(shown, x="count", y="item_id", orientation="h")
        fig.update_layout(
            xaxis_title="Clicks",
            yaxis_title="Item",
            yaxis={"type": "category"},
            margin=dict(l=10, r=10, t=10, b=10),
        )
        st.plotly_chart(fig, width="stretch")
    else:
        st.info("`top_items.csv` is not available.")

with col_b:
    st.subheader("Buy rate by session click depth")
    depth = data.get("buy_rate_by_clicks.csv")
    if depth is not None and not depth.empty:
        fig = px.bar(
            depth,
            x="clicks_bucket",
            y="buy_rate_pct",
            text="buy_rate_pct",
            hover_data=["sessions"],
        )
        fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        fig.update_layout(
            xaxis_title="Clicks in session",
            yaxis_title="Buy rate (%)",
            margin=dict(l=10, r=10, t=30, b=10),
        )
        st.plotly_chart(fig, width="stretch")
    else:
        st.info("`buy_rate_by_clicks.csv` is not available.")

st.subheader("Top categories: traffic vs conversion")
if categories is not None and not categories.empty:
    shown = categories.copy()
    if category_choice != "All":
        shown = shown[shown["category"].astype(str) == category_choice]
    shown = shown.nlargest(15, "total_clicks").sort_values("total_clicks")
    fig = px.bar(
        shown,
        x="total_clicks",
        y="category",
        orientation="h",
        color="click_conversion_rate_pct",
        color_continuous_scale="Blues",
        labels={
            "total_clicks": "Clicks",
            "category": "Category",
            "click_conversion_rate_pct": "Conversion (%)",
        },
    )
    fig.update_layout(
        yaxis={"type": "category"},
        coloraxis_colorbar_title="Conv. %",
        margin=dict(l=10, r=10, t=10, b=10),
    )
    st.plotly_chart(fig, width="stretch")
else:
    st.info("`category_summary.csv` is not available.")

# ---------------------------------------------------------------------------
# Findings
# ---------------------------------------------------------------------------
st.divider()
findings_col, model_col = st.columns([3, 2])

with findings_col:
    st.subheader("Key findings")
    bullets: list[str] = []

    month = data.get("purchases_by_month.csv")
    if month is not None and not month.empty and "transactions" in month.columns:
        best = month.loc[month["transactions"].idxmax()]
        bullets.append(
            f"Busiest purchase month: **{best['month']}** "
            f"({int(best['transactions']):,} transactions)."
        )

    purchases_hour = data.get("purchases_by_hour.csv")
    if purchases_hour is not None and not purchases_hour.empty:
        best_hour = purchases_hour.loc[purchases_hour["transactions"].idxmax()]
        bullets.append(
            f"Busiest purchase hour: **{int(best_hour['hour']):02d}:00 UTC** "
            f"({int(best_hour['transactions']):,} transactions)."
        )

    comparison = data.get("buy_vs_nobuy.csv")
    if comparison is not None and not comparison.empty:
        if session_type != "Both":
            comparison = comparison[comparison["session_type"] == session_type]
        for _, row in comparison.iterrows():
            bullets.append(
                f"**{row['session_type']}** sessions: {row['avg_clicks']} clicks on average, "
                f"median {row['median_clicks']} clicks, "
                f"median duration {row['median_duration_min']} min."
            )

    if categories is not None and not categories.empty:
        best_cat = categories.loc[categories["total_clicks"].idxmax()]
        bullets.append(
            f"Largest category: **{best_cat['category']}** with "
            f"{int(best_cat['total_clicks']):,} clicks and a "
            f"{best_cat['click_conversion_rate_pct']}% clicked-item conversion."
        )

    corr = data.get("click_purchase_correlation.csv")
    if corr is not None and not corr.empty:
        parts = [
            f"{row['method']} = {row['coefficient']}" for _, row in corr.iterrows()
        ]
        bullets.append(
            "Item views vs purchases correlation: " + ", ".join(parts) + "."
        )

    weak = data.get("weak_items.csv")
    if weak is not None and not weak.empty:
        top_weak = weak.iloc[0]
        bullets.append(
            f"Largest under-performing item: item **{top_weak['item_id']}** "
            f"({int(top_weak['views']):,} views, "
            f"{top_weak['item_conversion_rate'] * 100:.2f}% vs "
            f"{top_weak['category_conversion'] * 100:.2f}% category baseline)."
        )

    if bullets:
        for bullet in bullets:
            st.markdown(f"- {bullet}")
    else:
        st.info("Not enough result files to summarise findings.")

with model_col:
    st.subheader("Purchase-prediction model")
    metrics = data.get("model_metrics.csv")
    if metrics is not None and not metrics.empty:
        pivot = metrics.copy()
        pivot.columns = ["Metric", "Value"]
        st.dataframe(pivot, hide_index=True, width="stretch")
        auc = as_float(kpi(data, "Model AUC"))
        baseline = None
        match = metrics.loc[metrics["metric"] == "majority_baseline_accuracy", "value"]
        if not match.empty:
            baseline = as_float(match.iloc[0])
        if auc is not None:
            st.caption(
                "Logistic regression on session behaviour (clicks, viewed items, "
                "categories, duration), trained with balanced class weights. The labels "
                "are highly imbalanced, so AUC is more informative than accuracy"
                + (
                    f"; the majority-class baseline is {baseline:.3f}."
                    if baseline is not None
                    else "."
                )
            )
    else:
        st.info("`model_metrics.csv` is not available.")

# ---------------------------------------------------------------------------
# Purchases table
# ---------------------------------------------------------------------------
st.divider()
st.subheader("Purchase overview")
overview = data.get("purchase_overview.csv")
basket = data.get("basket_stats.csv")
time_to_buy = data.get("time_to_buy.csv")
tables = st.columns(3)
for column, (name, frame) in zip(
    tables,
    [
        ("Overview", overview),
        ("Basket", basket),
        ("Time to buy", time_to_buy),
    ],
):
    with column:
        st.markdown(f"**{name}**")
        if frame is not None and not frame.empty:
            st.dataframe(frame.T, width="stretch")
        else:
            st.info("Not available.")

st.caption(
    "Prices and quantities are missing (recorded as 0) for many purchase rows, so "
    "revenue figures would be a lower bound and are not shown. "
    "The dashboard only visualises saved results; all computation happens in the "
    "PySpark pipeline."
)
