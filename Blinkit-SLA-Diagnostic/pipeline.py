"""Reusable clean/check/summarize pipeline for the SLA diagnostic."""
from pathlib import Path
import pandas as pd

RAW_FILE = "orders_raw.csv"  # Change this single line only if the raw file is renamed.
STORES_FILE = "dark_stores.csv"
CLEAN_FILE = "orders_clean.csv"

def clean(raw: pd.DataFrame, stores: pd.DataFrame) -> pd.DataFrame:
    out = raw.drop_duplicates().copy()
    out = out.loc[out["customer_id"].astype(str).str.strip().ne("test_01")].copy()
    out = out.drop(columns=["city"]).merge(
        stores[["store_id", "city", "cluster"]],
        on="store_id", how="left", validate="many_to_one"
    )
    out["order_ts"] = pd.to_datetime(out["order_ts"])
    out["delivery_minutes"] = pd.to_numeric(out["delivery_minutes"], errors="coerce")
    return out

def check(raw: pd.DataFrame, clean_df: pd.DataFrame) -> None:
    dup = int(raw.duplicated().sum())
    dedup = raw.drop_duplicates()
    tests = int(dedup["customer_id"].astype(str).str.strip().eq("test_01").sum())
    rows = [
        ("Raw rows", len(raw)), ("Exact duplicates removed", dup),
        ("Test records removed", tests), ("Clean rows", len(clean_df)),
        ("Cancelled", int(clean_df.status.eq("cancelled").sum())),
        ("Delivered", int(clean_df.status.eq("delivered").sum()))
    ]
    print(pd.DataFrame(rows, columns=["Measure", "Count"]).to_string(index=False))

def summarize(clean_df: pd.DataFrame) -> None:
    d = clean_df.loc[clean_df.status.eq("delivered")].copy()
    d["on_time"] = d["delivery_minutes"] <= 10
    print("\nOverall compliance")
    print(f"{d.on_time.mean():.6%} ({int(d.on_time.sum())}/{len(d)})")
    print("\nCompliance by city")
    print(d.groupby("city").agg(orders=("order_id","size"),
          on_time=("on_time","sum"), compliance=("on_time","mean")).to_string())
    print("\nWorst cluster (highest late rate within city)")
    c = d.groupby(["city","cluster"]).agg(orders=("order_id","size"),
          late=("delivery_minutes", lambda x: int((x > 10).sum()))).reset_index()
    c["late_rate"] = c["late"] / c["orders"]
    c = c.sort_values(["city","late_rate"], ascending=[True,False])
    print(c.groupby("city").head(1).to_string(index=False))

if __name__ == "__main__":
    raw = pd.read_csv(RAW_FILE)
    stores = pd.read_csv(STORES_FILE)
    cleaned = clean(raw, stores)
    cleaned.to_csv(CLEAN_FILE, index=False)
    check(raw, cleaned)
    summarize(cleaned)
