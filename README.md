# Orders Data Cleaning

`clean_orders.py` cleans a messy orders file with pandas, saves `orders_clean.csv` and prints a report.

## Run

```
pip install pandas
python clean_orders.py
```

Other files with the same columns: `python clean_orders.py input.csv output.csv`

## Problems found (126 rows)

| Problem | Detail | Fix |
|---|---|---|
| Three date formats | 68 `2026-08-04`, 30 `17/08/2026`, 28 `15 Aug 2026` | `fix_dates`: all `YYYY-MM-DD` |
| City spellings | Mixed capitals (`lucknow`, `NAGPUR`); 20 values with extra spaces | `fix_cities`: 6 city names |
| Price formats | 27 values with `₹`; 5 values with commas (`₹1,899`) | `fix_prices`: numbers |
| Status words | Mixed capitals; `canceled` and `Cancelled` | `fix_statuses`: Delivered, Shipped, Returned, Cancelled |
| Duplicates | 6 exact duplicate rows | `remove_duplicates`: removed |
| Blank quantities | 10 rows | `fix_quantities`: kept blank |

## Decisions

- Slash dates are read as day/month/year.
- Blank quantities are not guessed. These rows stay in the data but are left out of revenue, so the true delivered revenue may be higher.
- Revenue is quantity × unit price for delivered orders only.

## Cleaning report

```
CLEANING REPORT
Rows before: 126
Rows after: 120
Exact duplicates removed: 6

Values rewritten (counted before removing duplicates):
  order_date: 58
  city: 35
  unit_price_inr: 27
  status: 51

Blank quantities kept: 10 (4 delivered, left out of revenue)

Revenue by city, delivered orders (INR):
  Pune        23,609
  Jaipur      18,804
  Lucknow     18,788
  Mumbai      18,273
  Indore      15,926
  Nagpur      12,019
  Total      107,419
```
