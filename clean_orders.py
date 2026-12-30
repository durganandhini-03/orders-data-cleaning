"""Clean a messy orders CSV and print a cleaning report.

Usage: python clean_orders.py [input.csv] [output.csv]
"""
import sys
import pandas as pd

DATE_FORMATS = ["%Y-%m-%d", "%d/%m/%Y", "%d %b %Y"]
STATUS_FIXES = {"Canceled": "Cancelled"}


def load_orders(path):
    """Read every column as text so nothing is converted silently."""
    return pd.read_csv(path, dtype=str, encoding="utf-8-sig")


def fix_dates(df):
    """Convert all date styles to YYYY-MM-DD. Slash dates are day first."""
    text = df["order_date"].str.strip()
    dates = pd.to_datetime(text, format=DATE_FORMATS[0], errors="coerce")
    for fmt in DATE_FORMATS[1:]:
        dates = dates.fillna(pd.to_datetime(text, format=fmt, errors="coerce"))
    bad = text.notna() & dates.isna()
    if bad.any():
        raise ValueError(f"Unknown date format: {text[bad].tolist()}")
    df["order_date"] = dates.dt.strftime("%Y-%m-%d")
    return df


def fix_cities(df):
    """Trim spaces and use one capitalisation per city."""
    df["city"] = df["city"].str.strip().str.title()
    return df


def fix_prices(df):
    """Remove the rupee sign and commas, then convert to a number."""
    text = df["unit_price_inr"].str.replace(r"[₹,\s]", "", regex=True)
    df["unit_price_inr"] = pd.to_numeric(text)
    return df


def fix_quantities(df):
    """Convert to whole numbers. Blanks stay blank rather than being guessed."""
    df["quantity"] = pd.to_numeric(df["quantity"]).astype("Int64")
    return df


def fix_statuses(df):
    """Use one spelling and capitalisation for each status."""
    df["status"] = df["status"].str.strip().str.title().replace(STATUS_FIXES)
    return df


def remove_duplicates(df):
    """Drop rows that are identical in every column."""
    return df.drop_duplicates().reset_index(drop=True)


def clean(raw):
    """Run every fix. Return the clean data and the cells changed per column."""
    df = raw.copy()
    changes = {}
    for column, fix in [("order_date", fix_dates), ("city", fix_cities),
                        ("unit_price_inr", fix_prices),
                        ("status", fix_statuses)]:
        df = fix(df)
        changed = df[column].astype(str) != raw[column].astype(str)
        changes[column] = int(changed.sum())
    df = fix_quantities(df)
    return remove_duplicates(df), changes


def revenue_by_city(df):
    """Revenue for delivered orders that have a quantity."""
    delivered = df[(df["status"] == "Delivered") & df["quantity"].notna()]
    revenue = delivered["quantity"] * delivered["unit_price_inr"]
    return revenue.groupby(delivered["city"]).sum().sort_values(ascending=False)


def print_report(raw, df, changes):
    print("CLEANING REPORT")
    print(f"Rows before: {len(raw)}")
    print(f"Rows after: {len(df)}")
    print(f"Exact duplicates removed: {len(raw) - len(df)}")
    print("\nValues rewritten (counted before removing duplicates):")
    for column, count in changes.items():
        print(f"  {column}: {count}")
    missing = df["quantity"].isna()
    delivered_missing = missing & (df["status"] == "Delivered")
    print(f"\nBlank quantities kept: {missing.sum()} "
          f"({delivered_missing.sum()} delivered, left out of revenue)")
    revenue = revenue_by_city(df)
    print("\nRevenue by city, delivered orders (INR):")
    for city, amount in revenue.items():
        print(f"  {city:<10}{int(amount):>8,}")
    print(f"  {'Total':<10}{int(revenue.sum()):>8,}")


def main():
    source = sys.argv[1] if len(sys.argv) > 1 else "messy-orders-sample.csv"
    target = sys.argv[2] if len(sys.argv) > 2 else "orders_clean.csv"
    raw = load_orders(source)
    df, changes = clean(raw)
    df.to_csv(target, index=False, encoding="utf-8")
    print_report(raw, df, changes)


if __name__ == "__main__":
    main()
