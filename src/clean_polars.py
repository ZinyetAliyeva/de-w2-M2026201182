"""Polars lazy equivalent of cleaning and completed-order city-month pivot."""
import polars as pl
from src.rules import CITY, MONTHS, OUTLIER_LIMIT

def lazy_pipeline(orders_path, customers_path, outlier_limit=OUTLIER_LIMIT, drop_outliers=False):
    customers=(pl.scan_ndjson(customers_path)
        .unique()
        .with_columns(
            pl.col("city").str.normalize("NFC").str.strip_chars().str.to_lowercase()
              .replace_strict(CITY,default=None).alias("city"),
            ("+994"+pl.col("phone").str.replace_all(r"\D","").str.replace(r"^(994|0)","")).alias("phone")
        ))
    orders=(pl.scan_csv(orders_path, null_values=["N/A"],schema_overrides={"amount":pl.Float64})
        .unique()
        .with_columns(pl.col("order_date").str.strptime(pl.Date,"%d.%m.%Y",strict=False),
                      pl.col("status").str.strip_chars().str.to_lowercase())
        .filter(pl.col("amount").is_not_null() & (pl.col("amount")>=0) &
                (pl.col("order_date").dt.year()==2026) &
                pl.col("status").is_in(["completed","cancelled","new"]))
        .with_columns((pl.col("amount")>outlier_limit).alias("outlier"),
                      (pl.col("amount")*100).round().cast(pl.Int64).alias("cents")))
    if drop_outliers: orders=orders.filter(~pl.col("outlier"))
    joined=orders.join(customers,on="customer_id",how="inner",validate="m:1")
    # Fixed 12 month columns implement the pivot in lazy API without eager pivot().
    result=(joined.filter(pl.col("status")=="completed")
        .with_columns(pl.col("order_date").dt.strftime("%Y-%m").alias("month"))
        .group_by("city").agg([
            pl.when(pl.col("month")==month).then(pl.col("cents")).otherwise(0).sum().alias(month)
            for month in MONTHS
        ]).sort("city"))
    return result
