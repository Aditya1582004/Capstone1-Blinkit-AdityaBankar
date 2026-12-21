"""Pandas and SQLite analysis for the Blinkit SLA diagnostic."""
import sqlite3
import math
import pandas as pd

CLEAN_FILE = "orders_clean.csv"
DB_FILE = "qc.db"
DAY_PART_ORDER = ["Morning", "Midday", "Afternoon", "Evening", "Night"]

def ci_compare(segment, comparison):
    n1, n2 = len(segment), len(comparison)
    gap = segment.mean() - comparison.mean()
    se = math.sqrt(segment.std(ddof=1)**2 / n1 + comparison.std(ddof=1)**2 / n2)
    return [n1, n2, segment.mean(), comparison.mean(), gap, se,
            gap - 1.96 * se, gap + 1.96 * se]

def main():
    all_clean = pd.read_csv(CLEAN_FILE, parse_dates=["order_ts"])
    d = all_clean.loc[all_clean.status.eq("delivered")].copy()
    d["on_time"] = d.delivery_minutes <= 10
    d["late"] = d.delivery_minutes > 10
    d["week"] = d.order_ts.dt.strftime("%W")
    d["hour"] = d.order_ts.dt.hour
    d["day_part"] = pd.cut(d.hour, [6, 10, 14, 18, 21, 23],
        labels=DAY_PART_ORDER)
    overall_late_rate = d.late.mean()

    con = sqlite3.connect(DB_FILE)
    pd.read_csv(CLEAN_FILE).to_sql("orders_clean", con, if_exists="replace", index=False)
    queries = {
      "overall": """SELECT COUNT(*) orders, SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END) on_time,
                    AVG(CASE WHEN delivery_minutes <= 10 THEN 1.0 ELSE 0.0 END) compliance
                    FROM orders_clean WHERE status='delivered'""",
      "city": """SELECT city, COUNT(*) orders,
                 SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END) on_time,
                 AVG(CASE WHEN delivery_minutes <= 10 THEN 1.0 ELSE 0.0 END) compliance
                 FROM orders_clean WHERE status='delivered' GROUP BY city ORDER BY city""",
      "week": """SELECT STRFTIME('%W', order_ts) week, COUNT(*) orders,
                 SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END) on_time,
                 AVG(CASE WHEN delivery_minutes <= 10 THEN 1.0 ELSE 0.0 END) compliance
                 FROM orders_clean WHERE status='delivered' GROUP BY week ORDER BY week"""
    }
    for name, sql in queries.items():
        print(f"\nSQL {name.upper()}")
        print(pd.read_sql_query(sql, con).to_string(index=False))
    con.close()

    print("\nPANDAS overall", d.on_time.mean())
    print("\nPANDAS city")
    print(d.groupby("city").on_time.agg(["count", "sum", "mean"]).to_string())

    # B1 day-part
    daypart = d.groupby("day_part", observed=True).agg(
        orders=("order_id", "size"), late_orders=("late", "sum"),
        compliance=("on_time", "mean"))
    print("\nB1 DAY-PART")
    print(daypart.to_string(float_format=lambda x: f"{x:.6f}"))

    # B2 cluster ranks: DENSE_RANK equivalent within city
    clusters = d.groupby(["city", "cluster"]).agg(
        orders=("order_id", "size"), late_orders=("late", "sum"),
        compliance=("on_time", "mean")).reset_index()
    clusters["late_rate"] = clusters.late_orders / clusters.orders
    clusters["rank"] = clusters.groupby("city").late_rate.rank(
        method="dense", ascending=False).astype(int)
    print("\nB2 CLUSTER RANKING")
    print(clusters.sort_values(["city", "rank"]).to_string(index=False,
        float_format=lambda x: f"{x:.6f}"))

    # B3 category and category splits
    category = d.groupby("category").agg(
        orders=("order_id", "size"), late_orders=("late", "sum"),
        compliance=("on_time", "mean")).sort_values("compliance")
    print("\nB3 CATEGORY")
    print(category.to_string(float_format=lambda x: f"{x:.6f}"))
    weakest = category.head(2).index
    print("\nB3 WEAKEST CATEGORIES BY CITY")
    print(d[d.category.isin(weakest)].groupby(["category", "city"]).agg(
        orders=("order_id", "size"), compliance=("on_time", "mean")).to_string(
        float_format=lambda x: f"{x:.6f}"))
    d["period_evening"] = d.day_part.astype(str).eq("Evening").map(
        {True: "Evening", False: "Other hours"})
    print("\nB3 WEAKEST CATEGORIES EVENING VS OTHER")
    print(d[d.category.isin(weakest)].groupby(
        ["category", "period_evening"]).agg(
        orders=("order_id", "size"), compliance=("on_time", "mean")).to_string(
        float_format=lambda x: f"{x:.6f}"))

    # B4 excess-late leaders for each required family
    segments = []
    for family, grouped in [
        ("Day-part", d.groupby("day_part", observed=True)),
        ("Cluster", d.groupby("cluster")),
        ("City x category", d.groupby(["city", "category"]))
    ]:
        for key, g in grouped:
            label = " x ".join(map(str, key if isinstance(key, tuple) else (key,)))
            late_n = int(g.late.sum())
            segments.append({"family": family, "segment": label,
                "orders": len(g), "late_orders": late_n,
                "compliance": g.on_time.mean(),
                "excess_late": late_n - len(g) * overall_late_rate})
    seg = pd.DataFrame(segments)
    leaders = seg.sort_values("excess_late", ascending=False).groupby(
        "family", sort=False).head(1).sort_values("excess_late", ascending=False)
    print("\nB4 TOP PATTERN PER FAMILY")
    print(leaders[["family", "segment", "orders", "compliance",
        "excess_late"]].to_string(index=False, float_format=lambda x: f"{x:.6f}"))

    # B5 confidence intervals for each B4 leader
    rows = []
    for _, r in leaders.iterrows():
        if r.family == "Day-part":
            mask = d.day_part.astype(str).eq(r.segment)
            comp = ~mask
            comparison = "all other day-parts"
        elif r.family == "Cluster":
            mask = d.cluster.eq(r.segment)
            comp = ~mask
            comparison = "all other clusters"
        else:
            city, cat = r.segment.split(" x ", 1)
            mask = d.city.eq(city) & d.category.eq(cat)
            comp = d.city.eq(city) & ~d.category.eq(cat)
            comparison = "other categories in same city"
        vals = ci_compare(d.loc[mask, "delivery_minutes"],
                          d.loc[comp, "delivery_minutes"])
        rows.append([r.segment, comparison] + vals)
    print("\nB5 CONFIDENCE INTERVALS")
    print(pd.DataFrame(rows, columns=["segment", "comparison", "n1", "n2",
        "mean1", "mean2", "gap", "SE", "CI_low", "CI_high"]).to_string(
        index=False, float_format=lambda x: f"{x:.6f}"))

    # B5 Ice Cream & Frozen vs Grocery & Staples
    for label, mask in [("all hours", pd.Series(True, index=d.index)),
                        ("outside Evening", ~d.day_part.astype(str).eq("Evening"))]:
        a = d.loc[mask & d.category.eq("Ice Cream & Frozen"), "delivery_minutes"]
        b = d.loc[mask & d.category.eq("Grocery & Staples"), "delivery_minutes"]
        print(f"\nB5 ICE CREAM VS GROCERY — {label}")
        print(ci_compare(a, b))

    # E3 X3 weekly Evening share and compliance
    d["is_evening"] = d.day_part.astype(str).eq("Evening")
    trend = d.groupby("week").apply(lambda g: pd.Series({
        "orders": len(g), "evening_orders": int(g.is_evening.sum()),
        "evening_share": g.is_evening.mean(),
        "evening_compliance": g.loc[g.is_evening, "on_time"].mean(),
        "outside_evening_compliance": g.loc[~g.is_evening, "on_time"].mean()
    }), include_groups=False)
    print("\nE3 X3 WEEKLY TREND")
    print(trend.to_string(float_format=lambda x: f"{x:.6f}"))

if __name__ == "__main__":
    main()
