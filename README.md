# Expense Sankey

An interactive Sankey diagram for visualizing annual expenses by category and trip.

## Setup

1. Place your expense data at `../data/all_purchases.csv` (relative to this directory).
2. Generate the HTML bundle:
   ```bash
   python3 generate_sankey.py
   ```
3. Serve the directory over HTTP (required — the app fetches the CSV at runtime):
   ```bash
   python3 -m http.server 8787
   ```
4. Open [http://localhost:8787/expense_sankey.html](http://localhost:8787/expense_sankey.html).

## CSV format

The app expects a CSV with at least these columns:

| Column | Description |
|--------|-------------|
| `Date` | Transaction date |
| `Description` | Merchant name |
| `Debit` | Amount (positive = expense) |
| `Category` | Expense category (e.g. `Restaurants`, `Merchandise`) |
| `Trip` | Optional trip tag (e.g. `Trip: NYC/Brooklyn`) |
| `Notes` | Optional freeform notes |

Rows with a `Trip` value are grouped under **Trips**; all others under **Everyday Spending**.

## Files

| File | Purpose |
|------|---------|
| `generate_sankey.py` | Build script — bundles `d3.v7.min.js` + `d3-sankey.min.js` into the HTML template |
| `d3.v7.min.js` | D3 v7 (bundled inline to avoid CDN dependency) |
| `d3-sankey.min.js` | D3 Sankey plugin (bundled inline) |
| `expense_sankey.html` | **Generated output** — not committed, regenerate as above |
