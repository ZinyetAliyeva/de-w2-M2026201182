"""Raw data profiling; no changes to source files."""
import pandas as pd
import unicodedata

def read_raw(orders_path, customers_path):
    orders = pd.read_csv(orders_path, dtype={"order_date":"string", "status":"string"})
    customers = pd.read_json(customers_path, lines=True)
    return orders, customers

def profile(orders, customers):
    for name, df in [("orders", orders), ("customers", customers)]:
        print(f"=== {name} shape: {df.shape} ===")
        df.info()
        print("Missing values:\n", df.isna().sum().to_string())
        for col in df.columns:
            print(f"value_counts({col}) top 8:\n", df[col].value_counts(dropna=False).head(8).to_string())
        print("Sample (random_state=1):\n", df.sample(15, random_state=1).to_string(index=False))
        print("describe(include=all):\n", df.describe(include="all").to_string())
        print("Exact duplicates:", int(df.duplicated().sum()))
    print("NFC fərqləri (city):", sum(unicodedata.normalize("NFC", x) != x for x in customers.city))
