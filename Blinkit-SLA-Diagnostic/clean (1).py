"""Clean raw Blinkit-style order records using the supplied dark-store lookup."""
from pathlib import Path
import pandas as pd

RAW_FILE = "orders_raw.csv"
STORES_FILE = "dark_stores.csv"
OUTPUT_FILE = "orders_clean.csv"

def clean(raw: pd.DataFrame, stores: pd.DataFrame) -> pd.DataFrame:
    """Remove exact duplicates and test records; standardize city and add cluster."""
    out = raw.drop_duplicates().copy()
    out = out.loc[out["customer_id"].astype(str).str.strip().ne("test_01")].copy()
    out = out.drop(columns=["city"]).merge(
        stores[["store_id", "city", "cluster"]],
        on="store_id", how="left", validate="many_to_one"
    )
    out["order_ts"] = pd.to_datetime(out["order_ts"])
    out["delivery_minutes"] = pd.to_numeric(out["delivery_minutes"], errors="coerce")
    return out

def reconciliation(raw: pd.DataFrame, clean_df: pd.DataFrame) -> pd.DataFrame:
    duplicates = int(raw.duplicated().sum())
    after_dedup = raw.drop_duplicates()
    tests = int(after_dedup["customer_id"].astype(str).str.strip().eq("test_01").sum())
    return pd.DataFrame([
        ["Raw rows", len(raw)],
        ["Exact duplicates removed", duplicates],
        ["Test records removed", tests],
        ["Clean rows", len(clean_df)],
        ["Cancelled", int(clean_df["status"].eq("cancelled").sum())],
        ["Delivered", int(clean_df["status"].eq("delivered").sum())],
    ], columns=["Measure", "Count"])

if __name__ == "__main__":
    raw = pd.read_csv(RAW_FILE)
    stores = pd.read_csv(STORES_FILE)
    cleaned = clean(raw, stores)
    cleaned.to_csv(OUTPUT_FILE, index=False)
    print(reconciliation(raw, cleaned).to_string(index=False))
    print(f"Checkpoint: {len(raw)} raw, {len(cleaned)} clean, "
          f"{int(cleaned.status.eq('cancelled').sum())} cancelled, "
          f"{int(cleaned.status.eq('delivered').sum())} delivered")
