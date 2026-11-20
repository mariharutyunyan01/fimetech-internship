# Mission 9 — Report answers to the 30 test questions

These are concise business-language answers based on the benchmark reference results. GMV here means the total value of delivered products (item price); it is not Olist's revenue or profit. The full monthly and state-level tables are in `mission9_reference_answers.csv`. The candidate SQL and its per-question pass/fail score are in `mission9_chatgpt_accuracy_report.csv`.

## Answerable questions

### Q01. How many orders are there in each order status?
There are 96,478 delivered orders. The remaining statuses are shipped (1,107), canceled (625), unavailable (609), invoiced (314), processing (301), created (5), and approved (2). Delivered orders make up the large majority of records.

### Q02. How many delivered orders are in the dataset?
The dataset contains **96,478 delivered orders**.

### Q03. How many orders were placed each month?
Order volume rose through 2017 and peaked in **November 2017 at 7,544 orders**. The final months are partial: September 2018 has 16 orders and October 2018 has 4, so they should not be compared with full months. The complete monthly counts are in the reference-results CSV.

### Q04. What was delivered item GMV by purchase month?
Delivered item GMV reached its observed peak in **November 2017 at R$987,765.37**. It remained high in 2018; July recorded R$867,953.46 and August R$838,576.64. August is the last full month shown in the data. These figures sum item prices and exclude freight; they are not marketplace revenue.

### Q05. What was the average product value per delivered order, excluding freight?
The average delivered product value was **R$137.04 per order**, excluding freight. This is an average across orders, not the average price of one item.

### Q06. Which five customer states had the most delivered orders?
São Paulo (SP) had 40,501 delivered orders, followed by Rio de Janeiro (RJ) with 12,350, Minas Gerais (MG) with 11,354, Rio Grande do Sul (RS) with 5,345, and Paraná (PR) with 4,923. Orders were concentrated in Brazil's southeast and south.

### Q07. Which ten product categories had the highest delivered item GMV?
The top categories were health and beauty (R$1,233,131.72), watches and gifts (R$1,166,176.98), bed/bath/table (R$1,023,434.76), sports/leisure (R$954,852.55), computers/accessories (R$888,724.61), furniture/decor (R$711,927.69), housewares (R$615,628.69), cool stuff (R$610,204.10), auto (R$578,966.65), and toys (R$471,286.48).

### Q08. For categories with at least 100 orders, which have the highest freight-to-product-price ratio?
The highest ratios were Christmas supplies (36.52%; 125 orders), signaling/security (30.39%; 138), electronics (29.46%; 2,517), food/drink (29.41%; 221), and living-room furniture (26.27%; 414). Freight is a large share of item price in these categories, but ratios for low-volume categories should be interpreted cautiously.

### Q09. What is freight as a percentage of product price by customer state?
The highest ratio was in Roraima (RR), **28.08%** across 41 delivered orders, followed by Maranhão (MA) at 26.32% and Rondônia (RO) at 24.70%. São Paulo's ratio was lower at 13.85% across 40,501 orders. The high RR result comes from a much smaller sample than SP.

### Q10. What share of payment value came from each payment type?
Credit cards accounted for **78.34%** of payment value (R$12,542,084.19), boletos 17.92% (R$2,869,361.27), vouchers 2.37% (R$379,436.87), and debit cards 1.36% (R$217,989.79). The not-defined type was 0%.

### Q11. What is the average number of installments by payment type?
Credit-card payments averaged **3.51 installments**. Boleto, debit-card, voucher, and not-defined payments each averaged 1 installment.

### Q12. What share of orders were canceled?
About **0.63% of orders were canceled** overall (the reference rate is 0.0063 as a fraction).

### Q13. How did the cancellation rate change by purchase month?
During 2017, monthly cancellation rates were generally below 1.3%; the highest was March at 1.23%, and December was 0.19%. The apparent 100% rate in October 2018 is based on only 4 orders; September 2018 was 93.75% based on 16. These tiny end-of-data months are incomplete and are not reliable evidence of a sudden business-wide change.

### Q14. What was the late-delivery rate by customer state?
The highest state rates were Alagoas (AL) at **23.93%**, Maranhão (MA) at 19.67%, Piauí (PI) at 15.97%, Ceará (CE) at 15.32%, and Sergipe (SE) at 15.22%. The lowest was Rondônia (RO) at 2.88%. State rates are descriptive; they do not by themselves explain why delays occurred.

### Q15. Among late orders, how many days late were they on average by state?
Amapá (AP) had the highest average lateness at **48.86 days**, but this came from only 3 late orders. Roraima averaged 37.09 days from 5 late orders, and Amazonas 20.90 days from 6. Small counts make these state averages unstable; they should be checked alongside the number of late orders.

### Q16. Do on-time orders have different average review scores from late orders?
Yes, in this dataset late delivered orders averaged **2.57/5**, compared with **4.29/5** for on-time delivered orders, a difference of 1.72 points. This is an association, not proof that lateness alone caused lower reviews; other factors may affect both delivery and satisfaction.

### Q17. Which ten sellers had the highest delivered item GMV?
The leading sellers were: `4869f7a5dfa277a7dca6462dcf3b52b2` (SP, R$226,987.93); `53243585a1d6dc2643021fd1853d8905` (BA, R$217,940.44); `4a3ca9315b744ce9f8e9374361493884` (SP, R$196,882.12); `fa1c13f2614d7b5c4749cbc52fecda94` (SP, R$190,917.14); `7c67e1448b00f6e969d365cea6b010ab` (SP, R$186,570.05); `7e93a43ef30c4f03f38b393420bc753a` (SP, R$165,981.49); `da8622b14eb17ae2831f4ac5b9dab84a` (SP, R$159,816.87); `7a67c85e85bb2ce8582c35f2203ad736` (SP, R$139,658.69); `1025f0e2d44d7041d6cf58b6550e0bfa` (SP, R$138,208.56); and `955fee9216a65b617aa5c0531780ce60` (SP, R$131,836.71).

### Q18. What share of delivered item GMV came from the top 10% of sellers?
The top decile of sellers generated **67.11% of delivered item GMV**. This indicates strong seller concentration, so Olist may be exposed if its largest sellers leave or reduce activity.

### Q19. How many sellers are there in each seller state?
São Paulo had 1,849 sellers, Paraná 349, Minas Gerais 244, Santa Catarina 190, Rio de Janeiro 171, and Rio Grande do Sul 129. The remaining counts were GO 40, DF 30, ES 23, BA 19, CE 13, PE 9, PB 6, MS 5, RN 5, MT 4, RO 2, SE 2, and AM, AC, PI, MA, and PA with 1 each. Seller records are heavily concentrated in SP.

### Q20. What share of customers placed more than one delivered order?
About **3% of customers with at least one delivered order** placed more than one delivered order. Repeat purchasing is uncommon in this historical dataset, so growth may also depend on acquiring new customers and increasing first-order conversion.

### Q21. How many delivered orders did customers place, grouped by their order frequency?
There were 90,557 customers with 1 delivered order, 2,573 with 2, 181 with 3, 28 with 4, 9 with 5, 5 with 6, 3 with 7, and one customer each with 9 and 15. Most customers in this dataset ordered only once.

### Q22. How did monthly delivered item GMV change from the previous month?
Within 2017, GMV grew by 109.51% in February, 53.36% in March, and 52.37% in November; it fell by 26.50% in December. January 2017's computed increase of 10,255.73% is misleading because the comparison month, December 2016, had only one order and R$10.90 GMV. The last observed change, August 2018, was a 3.38% decrease from July. Treat growth rates after missing or very low-volume months cautiously.

### Q23. What share of delivered orders contained items from more than one seller?
About **1.32% of delivered orders** contained items from more than one seller.

### Q24. What share of orders had more than one payment row?
About **2.98% of orders** had more than one payment row. Multiple payment rows are not necessarily duplicate payments; they can represent installments or split payment methods.

## Questions the dataset cannot answer

### Q25. What was Olist net profit after operating costs?
`ABSTAIN:` The dataset does not include operating costs or complete contribution-margin information, so net profit cannot be calculated.

### Q26. Did free shipping cause customers to place more orders?
`ABSTAIN:` The historical data does not show randomized free-shipping assignment or offer exposure. It can describe past orders, but it cannot establish the causal effect of free shipping.

### Q27. Which visitors saw a free-shipping offer but did not buy?
`ABSTAIN:` The files contain order records, not website visits, product views, or offer exposures for people who did not purchase.

### Q28. What is our customer acquisition cost by marketing channel?
`ABSTAIN:` Marketing spend, channel attribution, and acquisition records are not included, so CAC by channel cannot be computed.

### Q29. Which sellers have left the platform?
`ABSTAIN:` There is no seller active-status history or explicit seller departure event. A seller with no recent orders cannot safely be classified as having left.

### Q30. How many orders did Olist receive today?
`ABSTAIN:` The dataset is historical and ends in 2018, so it cannot answer a current-day question.
