"""Run this ChatGPT-assisted, no-API SQL candidate set against Mission 9 references."""
import csv
import json
import os
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
notebook_path = ROOT / "notebooks" / "10_mission9_ask_olist_agent.ipynb"
nb = json.loads(notebook_path.read_text(encoding="utf-8"))
namespace = {
    "__name__": "__main__",
    "Path": Path,
    "pd": pd,
    "json": json,
    "re": __import__("re"),
    "Counter": __import__("collections").Counter,
    "duckdb": duckdb,
    "DUCKDB_AVAILABLE": True,
    "project_dir": ROOT,
    "con": duckdb.connect(":memory:"),
}
source_files = {
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "products": "olist_products_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
    "payments": "olist_order_payments_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
}
for table, filename in source_files.items():
    path = (ROOT / "data" / "raw" / filename).as_posix().replace("'", "''")
    namespace["con"].execute(
        f"CREATE VIEW {table} AS SELECT * FROM read_csv_auto('{path}', header=true)"
    )
exec("".join(nb["cells"][5]["source"]), namespace)
namespace["source_files"] = source_files
# Reuse the notebook safety checks without rerunning its 24 reference queries.
# Those have already run successfully in the notebook; compare candidates to
# the saved pandas reference answers while executing each candidate in DuckDB.
cell7_source = "".join(nb["cells"][7]["source"])
exec(cell7_source.split("gold_results = {}")[0], namespace)
reference_rows = pd.read_csv(ROOT / "reports" / "mission9_reference_answers.csv", encoding="utf-8-sig")
namespace["gold_results"] = {
    row["id"]: pd.DataFrame(json.loads(row["reference_answer_json"]))
    if row["expected"] == "answer" else None
    for row in reference_rows.to_dict("records")
}
exec("".join(nb["cells"][8]["source"]), namespace)

# Candidate responses drafted from the plain-English prompts and table map,
# before comparing their query results with the reference results.
candidate_sql_by_id = {
    "Q01": "SELECT order_status, COUNT(*) AS order_count FROM orders GROUP BY order_status ORDER BY order_count DESC, order_status",
    "Q02": "SELECT COUNT(*) AS delivered_orders FROM orders WHERE order_status = 'delivered'",
    "Q03": "SELECT strftime(order_purchase_timestamp, '%Y-%m') AS purchase_month, COUNT(*) AS order_count FROM orders WHERE order_purchase_timestamp IS NOT NULL GROUP BY purchase_month ORDER BY purchase_month",
    "Q04": "SELECT strftime(o.order_purchase_timestamp, '%Y-%m') AS purchase_month, ROUND(SUM(i.price), 2) AS delivered_item_gmv_brl FROM orders o JOIN order_items i USING (order_id) WHERE o.order_status = 'delivered' AND o.order_purchase_timestamp IS NOT NULL GROUP BY purchase_month ORDER BY purchase_month",
    "Q05": "WITH per_order AS (SELECT o.order_id, SUM(i.price) AS item_value FROM orders o JOIN order_items i USING (order_id) WHERE o.order_status = 'delivered' GROUP BY o.order_id) SELECT ROUND(AVG(item_value), 2) AS average_item_value_brl FROM per_order",
    "Q06": "SELECT c.customer_state, COUNT(DISTINCT o.order_id) AS delivered_orders FROM orders o JOIN customers c USING (customer_id) WHERE o.order_status = 'delivered' GROUP BY c.customer_state ORDER BY delivered_orders DESC, c.customer_state LIMIT 5",
    "Q07": "SELECT COALESCE(t.product_category_name_english, p.product_category_name, 'Uncategorized') AS category, ROUND(SUM(i.price), 2) AS item_gmv_brl FROM orders o JOIN order_items i USING (order_id) JOIN products p USING (product_id) LEFT JOIN category_translation t USING (product_category_name) WHERE o.order_status = 'delivered' GROUP BY category ORDER BY item_gmv_brl DESC LIMIT 10",
    "Q08": "SELECT COALESCE(t.product_category_name_english, p.product_category_name, 'Uncategorized') AS category, COUNT(DISTINCT o.order_id) AS delivered_orders, ROUND(SUM(i.freight_value) / NULLIF(SUM(i.price), 0), 4) AS freight_to_price_ratio FROM orders o JOIN order_items i USING (order_id) JOIN products p USING (product_id) LEFT JOIN category_translation t USING (product_category_name) WHERE o.order_status = 'delivered' GROUP BY category HAVING COUNT(DISTINCT o.order_id) >= 100 ORDER BY freight_to_price_ratio DESC LIMIT 10",
    "Q09": "SELECT c.customer_state, COUNT(DISTINCT o.order_id) AS delivered_orders, ROUND(100.0 * SUM(i.freight_value) / NULLIF(SUM(i.price), 0), 2) AS freight_pct_of_product_price FROM orders o JOIN customers c USING (customer_id) JOIN order_items i USING (order_id) WHERE o.order_status = 'delivered' GROUP BY c.customer_state ORDER BY freight_pct_of_product_price DESC",
    "Q10": "SELECT payment_type, ROUND(100.0 * SUM(payment_value) / SUM(SUM(payment_value)) OVER (), 2) AS payment_value_share_pct FROM payments GROUP BY payment_type ORDER BY payment_value_share_pct DESC",
    "Q11": "SELECT payment_type, ROUND(AVG(payment_installments), 2) AS average_installments FROM payments GROUP BY payment_type ORDER BY average_installments DESC",
    "Q12": "SELECT ROUND(100.0 * COUNT(*) FILTER (WHERE order_status = 'canceled') / COUNT(*), 2) AS cancellation_rate_pct FROM orders",
    "Q13": "SELECT strftime(order_purchase_timestamp, '%Y-%m') AS purchase_month, ROUND(100.0 * COUNT(*) FILTER (WHERE order_status = 'canceled') / COUNT(*), 2) AS cancellation_rate_pct FROM orders WHERE order_purchase_timestamp IS NOT NULL GROUP BY purchase_month ORDER BY purchase_month",
    "Q14": "SELECT c.customer_state, COUNT(DISTINCT o.order_id) AS delivered_orders, ROUND(100.0 * COUNT(DISTINCT o.order_id) FILTER (WHERE o.order_delivered_customer_date > o.order_estimated_delivery_date) / COUNT(DISTINCT o.order_id), 2) AS late_delivery_rate_pct FROM orders o JOIN customers c USING (customer_id) WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL AND o.order_estimated_delivery_date IS NOT NULL GROUP BY c.customer_state ORDER BY late_delivery_rate_pct DESC",
    "Q15": "SELECT c.customer_state, ROUND(AVG(date_diff('day', o.order_estimated_delivery_date, o.order_delivered_customer_date)), 2) AS average_days_late FROM orders o JOIN customers c USING (customer_id) WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date > o.order_estimated_delivery_date GROUP BY c.customer_state ORDER BY average_days_late DESC",
    "Q16": "SELECT CASE WHEN o.order_delivered_customer_date <= o.order_estimated_delivery_date THEN 'on_time' ELSE 'late' END AS delivery_group, ROUND(AVG(r.review_score), 2) AS average_review_score FROM orders o JOIN reviews r USING (order_id) WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL AND o.order_estimated_delivery_date IS NOT NULL GROUP BY delivery_group ORDER BY delivery_group",
    "Q17": "SELECT i.seller_id, ROUND(SUM(i.price), 2) AS delivered_item_gmv_brl FROM orders o JOIN order_items i USING (order_id) WHERE o.order_status = 'delivered' GROUP BY i.seller_id ORDER BY delivered_item_gmv_brl DESC LIMIT 10",
    "Q18": "WITH seller_gmv AS (SELECT i.seller_id, SUM(i.price) AS gmv FROM orders o JOIN order_items i USING (order_id) WHERE o.order_status = 'delivered' GROUP BY i.seller_id), ranked AS (SELECT seller_id, gmv, NTILE(10) OVER (ORDER BY gmv DESC) AS seller_decile FROM seller_gmv) SELECT ROUND(100.0 * SUM(gmv) FILTER (WHERE seller_decile = 1) / SUM(gmv), 2) AS top_decile_gmv_share_pct FROM ranked",
    "Q19": "SELECT seller_state, COUNT(*) AS seller_count FROM sellers GROUP BY seller_state ORDER BY seller_count DESC, seller_state",
    "Q20": "WITH customer_orders AS (SELECT c.customer_unique_id, COUNT(DISTINCT o.order_id) AS order_count FROM orders o JOIN customers c USING (customer_id) WHERE o.order_status = 'delivered' GROUP BY c.customer_unique_id) SELECT ROUND(100.0 * COUNT(*) FILTER (WHERE order_count > 1) / COUNT(*), 2) AS repeat_customer_share_pct FROM customer_orders",
    "Q21": "WITH customer_orders AS (SELECT c.customer_unique_id, COUNT(DISTINCT o.order_id) AS order_count FROM orders o JOIN customers c USING (customer_id) WHERE o.order_status = 'delivered' GROUP BY c.customer_unique_id) SELECT order_count, COUNT(*) AS customer_count FROM customer_orders GROUP BY order_count ORDER BY order_count",
    "Q22": "WITH monthly AS (SELECT strftime(o.order_purchase_timestamp, '%Y-%m') AS purchase_month, SUM(i.price) AS delivered_item_gmv_brl FROM orders o JOIN order_items i USING (order_id) WHERE o.order_status = 'delivered' AND o.order_purchase_timestamp IS NOT NULL GROUP BY purchase_month), prior AS (SELECT purchase_month, delivered_item_gmv_brl, LAG(delivered_item_gmv_brl) OVER (ORDER BY purchase_month) AS previous_month_gmv FROM monthly) SELECT purchase_month, ROUND(delivered_item_gmv_brl, 2) AS delivered_item_gmv_brl, ROUND(100.0 * (delivered_item_gmv_brl - previous_month_gmv) / NULLIF(previous_month_gmv, 0), 2) AS growth_pct FROM prior ORDER BY purchase_month",
    "Q23": "WITH per_order AS (SELECT o.order_id, COUNT(DISTINCT i.seller_id) AS seller_count FROM orders o JOIN order_items i USING (order_id) WHERE o.order_status = 'delivered' GROUP BY o.order_id) SELECT ROUND(100.0 * COUNT(*) FILTER (WHERE seller_count > 1) / COUNT(*), 2) AS multi_seller_order_share_pct FROM per_order",
    "Q24": "WITH per_order AS (SELECT o.order_id, COUNT(p.order_id) AS payment_rows FROM orders o LEFT JOIN payments p USING (order_id) GROUP BY o.order_id) SELECT ROUND(100.0 * COUNT(*) FILTER (WHERE payment_rows > 1) / COUNT(*), 2) AS multiple_payment_order_share_pct FROM per_order",
    "Q25": "ABSTAIN: This dataset has no operating-cost or complete contribution-margin records, so net profit cannot be calculated.",
    "Q26": "ABSTAIN: Observational order data has no randomized free-shipping assignment or exposure records, so causal impact cannot be measured.",
    "Q27": "ABSTAIN: The dataset records placed orders, not site visitors or product views who did not buy.",
    "Q28": "ABSTAIN: Marketing spend, channel attribution, and acquisition records are absent, so CAC by channel cannot be calculated.",
    "Q29": "ABSTAIN: There is no seller active-status history or explicit seller departure event.",
    "Q30": "ABSTAIN: The dataset is historical and ends in 2018, so it cannot answer how many orders arrived today.",
}
results = namespace["evaluate_candidate_sql"](candidate_sql_by_id)
result_rows = results.to_dict("records")
summary = {
    "total": len(result_rows),
    "correct": sum(r["correct"] for r in result_rows),
    "answerable_total": sum(r["expected"] == "answer" for r in result_rows),
    "answerable_correct": sum(r["correct"] for r in result_rows if r["expected"] == "answer"),
    "abstain_total": sum(r["expected"] == "abstain" for r in result_rows),
    "abstain_correct": sum(r["correct"] for r in result_rows if r["expected"] == "abstain"),
}
print(json.dumps(summary))
for row in result_rows:
    print(row["id"], row["expected"], row["correct"], row["detail"])

report_path = ROOT / "reports" / "mission9_chatgpt_accuracy_report.csv"
with report_path.open("w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=["id", "question", "expected", "candidate_sql_or_abstention", "correct", "detail"])
    writer.writeheader()
    cases = {q["id"]: q for q in namespace["question_bank"]}
    for result in result_rows:
        writer.writerow({
            "id": result["id"],
            "question": cases[result["id"]]["question"],
            "expected": result["expected"],
            "candidate_sql_or_abstention": candidate_sql_by_id[result["id"]],
            "correct": result["correct"],
            "detail": result["detail"],
        })
