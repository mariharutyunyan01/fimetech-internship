# Final question log — Fimetech internship

This log gathers the Mission 10 wrap-up and profession questions. It summarizes what the historical public Olist dataset supports and separates findings from hypotheses. For the delivery scenario and its assumptions, see [`mission10_wrap_up.md`](mission10_wrap_up.md).

## The project's big question

### Why do customers of an online marketplace stay or leave, and what could the business do about it?

The Olist files do not directly record why a buyer stopped purchasing, and they do not identify a true “churn” event. They do show that repeat buying was uncommon: about **3%** of customers with a delivered order placed more than one delivered order in the observed period. The analysis also found that late-delivery orders had lower average review scores than on-time orders, but that is an association and does not establish that lateness caused a customer to leave.

So the careful conclusion is: **we can describe repeat buying and service experiences, but cannot prove why an individual customer stayed or left from these files alone.** Olist could investigate clearer delivery promises, reliable fulfillment, useful product selection, and a smoother first purchase. It should test changes with randomized experiments and track conversion, repeat purchase, refunds, and contribution margin over time. The 3% figure is historical and affected by the dataset's time window; it should not be treated as a current company retention rate.

## Mission 10 — business wrap-up

### If we cut late deliveries by half, how much revenue could we keep? What did I have to assume?

Of 96,470 delivered orders with both an actual and promised delivery date, 7,826 (8.11%) were late. Halving that count means about 3,913 fewer late orders. At the observed late-order average of about R$148.09 in delivered item GMV, those orders represent about **R$579,460 in item GMV associated with the scenario**. That is not revenue saved: those products were already delivered and the public data does not say which future purchases or refunds were caused by delays. Any “kept revenue” estimate needs an assumed loss rate and should be labeled a scenario. Olist commission revenue and profit also cannot be calculated without its take rate and costs. See the detailed sensitivity table in [`mission10_wrap_up.md`](mission10_wrap_up.md).

### Which finding would a skeptical reader question first?

I would expect questions about causal claims, small or incomplete samples, and whether the benchmark represents real-world use. For example, the late-delivery/review gap may also reflect product, seller, distance, or other differences; the Mission 9 agent matched 17/30 benchmark answers (11/24 answerable SQL questions); the Mission 7 time block had been inspected during earlier exploration; and the Mission 6 hand-labeled sample has only 100 Portuguese reviews. I should show definitions and limitations beside the result and avoid presenting associations as causes.

### What would I need from a real company that this public data does not have?

I would ask for recent privacy-governed data on the purchase funnel and marketing exposure, customer cohorts and later orders, refunds and contribution margin, delivery scans and delay reasons, seller activation and availability, and randomized experiment assignment and outcomes. I would also need agreed metric definitions, access controls, and a data dictionary. These would help determine whether a proposed change causes better customer outcomes and positive business value.

## About the profession

### What does a data scientist at a company do on a normal day?

A normal day varies by team. A data scientist may meet with product, operations, or marketing partners to clarify a decision; check whether the needed data exists and what its fields mean; query and clean data; analyze trends or build and validate a statistical or machine-learning model; then explain the result, caveats, and recommended next step. They may also maintain analysis code, check model performance, or help plan an experiment. The work includes communication and problem definition, not just coding or training models. This matches the duties described by the [U.S. Bureau of Labor Statistics](https://www.bls.gov/ooh/math/data-scientists.htm) and [O*NET](https://www.onetonline.org/link/summary/15-2051.00).

### Data analyst vs data scientist vs ML engineer: what is the difference?

The titles overlap across companies, but a useful distinction is:

| Role | Main focus | Example from this internship |
|---|---|---|
| Data analyst | Define and calculate business measures, investigate patterns, and communicate them through reports or dashboards. | Monthly GMV and order KPIs, state comparisons, and the Mission 10 dashboard. |
| Data scientist | Use statistical analysis, experiments, and predictive models to answer less certain questions and estimate what may happen or what could cause change. | Retention and cohort analysis, delivery-risk modeling, demand forecasting, and A/B test design. |
| ML engineer | Turn models into reliable software: build repeatable data/model pipelines, deploy them, monitor them, and maintain performance and access controls. | A production version of the delivery-risk model or a supported natural-language-to-SQL service. |

These are typical emphases, not strict boundaries. A smaller company may have one person doing parts of all three. The descriptions align with [O*NET's BI Analyst tasks](https://www.onetonline.org/link/summary/15-2051.01), the [BLS data scientist profile](https://www.bls.gov/ooh/math/data-scientists.htm), and [Google Cloud's ML engineer role overview](https://cloud.google.com/learn/certification/machine-learning-engineer).

### Which AUA courses connect to what I did here?

If I am following AUA's BS in Data Science curriculum, the closest course connections in the published curriculum map are:

- **CS 107 Probability, CS 108 Statistics 1, and DS 110 Statistics 2:** uncertainty, sampling, model evaluation, tests, and A/B experiments.
- **DS 120 Programming for Data Science:** Python, pandas, and reproducible analysis.
- **DS 205 Database Systems:** tables, joins, SQL, and data modeling.
- **DS 116 Data Visualization:** charts, KPI communication, and dashboard design.
- **CS 251 Machine Learning:** train/test splits, leakage, classification, forecasting-related modeling, and evaluation.
- **DS 207 Time Series Forecasting:** trend, seasonality, baseline forecasts, and error measures.
- **DS 206 Business Intelligence:** business metrics and decision-support reporting.

These are connections to topics in the project, not a claim that I have taken these courses. Course names and requirements can change; confirm the current catalog and your own degree plan with AUA. Sources: [AUA BS Data Science program](https://cse.aua.am/ds/) and [published curriculum map](https://catalog.aua.am/wp-content/uploads/2025/10/BS-in-Data-Science-Curriculum-Map2025.pdf).

### Which parts of this work can AI agents do alone, and which still need a person?

An agent can help draft SQL or Python, explain unfamiliar code, suggest charts, summarize outputs, generate a first-pass report, or compare a model with a baseline. It can also run a bounded task when inputs, permissions, and success criteria are explicit. It can still produce plausible-looking errors: in this project's Mission 9 benchmark, the candidate matched 17 of 30 results overall and 11 of 24 answerable SQL questions.

A person must define the real business question and metric, check joins and calculations against the source data, decide whether the sample and evaluation are fair, protect customer information, separate correlation from causation, and choose whether a recommendation is appropriate. People remain accountable for sending data to external services, deploying a system, and decisions that affect customers or employees. In this project the “Ask Olist” panel is a fixed benchmark replay, not an autonomous SQL agent; it makes no external API calls.

## Wrap-up conclusion

This internship shows how customer and operational data can inform decisions: define a measure, check the data, compare plausible explanations, quantify uncertainty, and communicate limits. For Olist, the strongest practical next step is to measure current repeat purchase and delivery outcomes with company data, then test targeted improvements. The public dataset supports hypotheses and scenario planning, not a definitive explanation of churn or a causal revenue-savings claim.
