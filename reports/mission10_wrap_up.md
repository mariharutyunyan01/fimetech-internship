# Mission 10 — Wrap-up

This wrap-up separates what the public Olist files show from assumptions needed for business decisions. Currency figures below are Brazilian reais (BRL). Item GMV means the total value of products sold; it is not Olist's commission revenue or profit.

## 1. If we cut late deliveries by half, how much revenue could we keep? What did I have to assume?

Among **96,470 delivered orders with both actual and promised delivery dates**, **7,826 (8.11%) were late**. Their delivered item GMV was **R$1,158,920.51**, or an average of about **R$148.09 per late order**.

If the number of late deliveries fell by half, that would mean about **3,913 fewer late orders**. Assuming those orders have the same average GMV as the late orders in the dataset, about **R$579,460 of item GMV** would be associated with the orders shifted from late to on time.

That amount is **not measured revenue saved**: the orders were delivered and their product sales already occurred. To estimate revenue kept, I would also have to assume that lateness would otherwise cause some sales to be lost—for example, through refunds or customers not returning. The public data does not show that causal effect or future purchases. For illustration only:

| Assumed share of shifted-order GMV that would otherwise be lost | Illustrative GMV protected |
|---:|---:|
| 0% | R$0 |
| 10% | about R$57,946 |
| 25% | about R$144,865 |
| 100% (extreme upper bound) | about R$579,460 |

The 10% and 25% cases are scenarios, not estimates from the data. The 100% case is an intentionally generous ceiling. Olist's own revenue cannot be calculated because the files do not provide its commission rate, costs, or profit margin. A real estimate would need a controlled intervention or company data linking delivery performance to refunds, cancellations, repeat buying, and contribution margin.

## 2. Which of my findings would a skeptical reader question first?

I would expect the most questions about findings that imply cause and effect, or rely on small samples:

- **Late deliveries and reviews:** late orders averaged 2.57/5 versus 4.29/5 for on-time orders, but that is an association. Product problems, seller performance, distance, or other factors could influence both lateness and reviews.
- **The Mission 9 agent score:** the ChatGPT-assisted candidate matched 17/30 results overall, including 11/24 answerable SQL questions. The benchmark is small and exact-result scoring penalizes mismatched units or missing output fields. It is useful for finding errors, but it is not evidence that the agent is ready for business decisions.
- **The Mission 7 model evaluation:** the newest time block had been inspected in an earlier exploratory pass, so it is not a fully untouched final test. The report discloses this limitation.
- **The Mission 6 review labels:** the hand-labeled sample contains only 100 Portuguese reviews, and translation or interpretation may affect the labels and comparison.
- **Edge-month trends and small groups:** the dataset covers 2016–2018 and has incomplete beginning/end months. Extreme rates from just a few orders, and averages from states with very few late orders, are unstable.

I would present these as measured patterns and prototypes, state the limits beside each result, and avoid describing correlation as proof of cause.

## 3. What would I need from a real company that this public data does not have?

To make these findings actionable, I would ask for privacy-approved, time-stamped company data such as:

- **Revenue and unit economics:** marketplace commission/take rate, discounts, refunds, chargebacks, variable costs, support and logistics costs, and contribution margin by order.
- **Customer and marketing funnel:** site visits and product views, offer exposure, acquisition channel and spend, customer cohorts, and later purchases or churn.
- **Delivery operations:** promised-date history, carrier scans and handoffs, warehouse/inventory status, stockouts, route and distance details, and the reason for each delay or cancellation.
- **Seller lifecycle:** seller activation and deactivation dates, suspensions, listing availability, and seller responses to operational issues.
- **Experiment records:** randomized free-shipping assignment, who actually saw or used the offer, dates, eligibility, and outcomes for buyers and non-buyers.
- **Current, governed data:** recent records, clear metric definitions, access controls, and privacy rules appropriate for customer-level analysis.

These records would help test whether an intervention changes customer behavior and whether any added GMV becomes incremental company revenue or profit.

## App deliverable and operating note

The accompanying Streamlit dashboard brings together the project KPIs and clearly labels the limits of public data. Its “Ask Olist” panel replays the fixed 30-question Mission 9 benchmark; it does not generate new SQL or call an external LLM. The saved benchmark result is 17/30 overall (11/24 answerable questions, with all 6/6 intended abstentions correct), so this prototype is a demonstration and is not safe for operational decisions. The dashboard uses a small aggregate-only bundle; raw CSVs and credentials stay out of the repository. See `DEPLOYMENT.md` for local and Community Cloud instructions.
