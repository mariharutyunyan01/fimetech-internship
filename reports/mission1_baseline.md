# Mission 1 — KPI baseline (first pass)

## Scope and definitions

This analysis uses the public Olist order, item, and customer tables. It counts delivered orders and sums item `price` as a gross merchandise value (GMV) estimate. Freight, refunds, payment settlement, profit, and accounting revenue are not represented by this measure. Orders are grouped by purchase date; customer state is the geographic field.

## Baseline results

- Source orders: **99,441** (purchase timestamps from **2016-09-04** through **2018-10-17**).
- Delivered orders: **96,478**.
- Delivered item-price GMV: **R$ 13,221,498.11**.
- Delivered average order value: **R$ 137.04** (GMV divided by distinct delivered orders).
- Status rates among all orders: **0.63% canceled**, **0.61% unavailable**. These rates are separate from delivered GMV.
- Top five states by delivered GMV: **SP R$ 5,067,633.16 (38.3%)**, **RJ R$ 1,759,651.13 (13.3%)**, **MG R$ 1,552,481.83 (11.7%)**, **RS R$ 728,897.47 (5.5%)**, and **PR R$ 666,063.51 (5.0%)**.
- Largest delivered purchase month: **November 2017**, with **R$ 987,765.37** GMV across **7,289 orders**.

## Data-quality and interpretation notes

- September 2016 and October 2018 are partial purchase months.
- Delivered orders have a very sparse start: September 2016 has 1, November 2016 has 0, and December 2016 has 1. A raw month-over-month percentage after a one-order month would be misleading, so the notebook hides growth after fewer than 100 prior-month deliveries.
- The latest purchase timestamp is October 17, 2018, but the latest **delivered order's purchase date is August 29, 2018**. Recent orders have not yet reached delivered status in this data snapshot; do not interpret the apparent September/October delivered-sales drop as a true collapse.
- Month-over-month changes are not shown for partial months, zero-delivery months, or low-base comparisons.
- Item prices estimate GMV; they are not Olist's accounting revenue. The state is the customer's state.

## Next discussion

Before presenting this as a business conclusion, decide whether Mission 1 asks for all placed orders or completed/delivered orders as the headline denominator. This first pass uses delivered orders for realized-sales GMV and all orders for cancellation/unavailable rates. Explain that choice in the final KPI definition.
