"""Transparent, deterministic analytics over the supplied order records."""
from pathlib import Path
from datetime import date
import pandas as pd

REQUIRED = {
    "order_id", "order_date", "product_category", "region", "revenue",
    "unit_price", "customer_rating", "delivery_days", "quantity",
    "payment_method", "discount",
}


def read_orders(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    missing = REQUIRED - set(df.columns)
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(sorted(missing)))
    if df.empty:
        raise ValueError("Dataset contains no orders.")
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    if df["order_date"].isna().any():
        raise ValueError("Dataset contains invalid order dates.")
    for col in ("revenue", "unit_price", "customer_rating", "delivery_days", "quantity", "discount"):
        values = pd.to_numeric(df[col], errors="coerce")
        if values.isna().any() or not values.map(lambda v: abs(v) < float("inf")).all():
            raise ValueError(f"Dataset contains missing or invalid {col} values.")
        df[col] = values
    for col in ("order_id", "product_category", "region", "payment_method"):
        if df[col].isna().any():
            raise ValueError(f"Dataset contains missing {col} values.")
    if df["order_id"].duplicated().any():
        raise ValueError("Expected one row per unique order ID.")
    if (df[["revenue", "unit_price", "delivery_days", "quantity"]] < 0).any().any():
        raise ValueError("Dataset contains negative monetary, delivery or quantity values.")
    if not df.customer_rating.between(1, 5).all() or not df.discount.between(0, 1).all():
        raise ValueError("Rating must be 1–5 and discount must be a fraction 0–1.")
    return df


def select_orders(df, category, regions, payments, start: date, end: date):
    """Inclusive date range with intersection of independent filter selections."""
    mask = df.order_date.dt.date.between(start, end)
    if category != "All":
        mask &= df.product_category.eq(category)
    mask &= df.region.isin(regions) & df.payment_method.isin(payments)
    return df.loc[mask]


def metrics(df):
    n = len(df)
    revenue = float(df.revenue.sum())
    return dict(
        revenue=revenue, orders=n, units=int(df.quantity.sum()),
        average_order=revenue/n if n else 0,
        rating=float(df.customer_rating.mean()) if n else 0,
        delivery=float(df.delivery_days.mean()) if n else 0,
        avg_discount=float(df.discount.mean()) if n else 0,
        high_rating=float(df.customer_rating.ge(4).mean()) if n else 0,
        fast_delivery=float(df.delivery_days.le(3).mean()) if n else 0,
    )


def mix(df, key):
    """Both shares use the selected dataset as denominator, not the whole file."""
    result = df.groupby(key, as_index=False, observed=True).agg(
        revenue=("revenue", "sum"), orders=("order_id", "size"),
        units=("quantity", "sum")
    )
    revenue = df.revenue.sum()
    count = len(df)
    result["revenue_share"] = result.revenue / revenue if revenue else 0.0
    result["order_share"] = result.orders / count if count else 0.0
    return result.sort_values("revenue", ascending=False)


def trend(df, granularity):
    periods = {"Monthly": "M", "Quarterly": "Q", "Yearly": "Y"}
    freq = periods[granularity]
    result = df.assign(period=df.order_date.dt.to_period(freq).dt.start_time).groupby(
        "period", as_index=False
    ).agg(revenue=("revenue", "sum"), orders=("order_id", "size"))
    return result


def payment_by_region(df):
    """Payment share within each region (each populated region sums to 100%)."""
    g = df.groupby(["region", "payment_method"], as_index=False, observed=True).agg(
        orders=("order_id", "size")
    )
    g["share"] = g.orders / g.groupby("region").orders.transform("sum")
    return g


def customer_bands(df, field):
    """Descriptive ranges, not an SLA or inferred satisfaction labels."""
    if field == "rating":
        col, edges, names = "customer_rating", [0, 3, 4, float("inf")], ["Below 3.0", "3.0–3.9", "4.0–5.0"]
    else:
        col, edges, names = "delivery_days", [-1, 4, 8, float("inf")], ["1–3 days", "4–7 days", "8+ days"]
    bins = pd.cut(df[col], bins=edges, labels=names, right=False)
    counts = bins.value_counts(sort=False).rename_axis("band").reset_index(name="orders")
    counts["share"] = counts.orders / len(df) if len(df) else 0.0
    return counts


def segment_summary(df):
    result = df.groupby(["product_category","region"], as_index=False).agg(
        Orders=("order_id","size"), Revenue=("revenue","sum"), Units=("quantity","sum"),
        Rating=("customer_rating","mean"), Delivery_days=("delivery_days","mean"),
    )
    result["Avg order value"] = result.Revenue / result.Orders
    total = result.Revenue.sum()
    result["Revenue share (%)"] = (result.Revenue / total * 100) if total else 0.0
    return result.rename(columns={
        "product_category":"Category", "region":"Region", "Delivery_days":"Avg delivery days"
    }).sort_values("Revenue",ascending=False)
