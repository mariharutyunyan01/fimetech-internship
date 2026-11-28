"""Build the small, public-data bundle used by the Mission 10 app.

Run from the project root:
    uv run python build_dashboard_data.py

Raw Olist CSVs remain local and ignored by Git. The generated bundle contains
aggregate results and the fixed 30-question benchmark, not customer rows.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed" / "mission10_dashboard.json"
SOURCE_FILES = {
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "products": "olist_products_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
    "payments": "olist_order_payments_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
}
FORBIDDEN_SQL = re.compile(
    r"\b(INSERT|UPDATE|DELETE|CREATE|DROP|ALTER|COPY|ATTACH|DETACH|INSTALL|LOAD|EXPORT|IMPORT)\b",
    re.I,
)
EXTERNAL_READ = re.compile(r"\b(READ_CSV|READ_PARQUET|READ_JSON|GLOB)\s*\(", re.I)


def json_safe(value):
    if isinstance(value, dict):
        return {str(key): json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_safe(item) for item in value]
    if pd.isna(value):
        return None
    if hasattr(value, "item"):
        value = value.item()
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return value


def run_read_only(con: duckdb.DuckDBPyConnection, sql: str) -> list[dict]:
    cleaned = sql.strip().rstrip(";").strip()
    if ";" in cleaned or not re.match(r"(?is)^\s*(SELECT|WITH)\b", cleaned):
        raise ValueError("Only one read-only SELECT/CTE is allowed.")
    if FORBIDDEN_SQL.search(cleaned) or EXTERNAL_READ.search(cleaned):
        raise ValueError("Blocked SQL operation.")
    return json_safe(con.execute(cleaned).fetchdf().to_dict(orient="records"))


def answer(reference_map: dict[str, list[dict]], question_id: str) -> list[dict]:
    return reference_map.get(question_id, [])


def main() -> None:
    missing = [filename for filename in SOURCE_FILES.values() if not (RAW / filename).exists()]
    if missing:
        raise FileNotFoundError(
            "Missing Olist CSVs in data/raw: " + ", ".join(missing)
        )

    references_frame = pd.read_csv(
        ROOT / "reports" / "mission9_reference_answers.csv", encoding="utf-8-sig"
    )
    candidates_frame = pd.read_csv(
        ROOT / "reports" / "mission9_chatgpt_accuracy_report.csv", encoding="utf-8-sig"
    ).fillna("")
    questions_frame = pd.read_csv(
        ROOT / "reports" / "mission9_question_bank.csv", encoding="utf-8-sig"
    ).fillna("")
    reference_map = {
        row["id"]: json.loads(row["reference_answer_json"])
        for row in references_frame.to_dict(orient="records")
    }
    candidates = {row["id"]: row for row in candidates_frame.to_dict(orient="records")}

    con = duckdb.connect(":memory:")
    for table, filename in SOURCE_FILES.items():
        path = (RAW / filename).resolve().as_posix().replace("'", "''")
        con.execute(
            f"CREATE VIEW {table} AS SELECT * FROM read_csv_auto('{path}', header=true)"
        )

    statuses = answer(reference_map, "Q01")
    counts_by_month = {row["purchase_month"]: row for row in answer(reference_map, "Q03")}
    gmv_by_month = {row["purchase_month"]: row for row in answer(reference_map, "Q04")}
    growth_by_month = {row["purchase_month"]: row for row in answer(reference_map, "Q22")}
    monthly = []
    for month in sorted(set(counts_by_month) | set(gmv_by_month)):
        count_row = counts_by_month.get(month, {})
        gmv_row = gmv_by_month.get(month, {})
        growth_row = growth_by_month.get(month, {})
        monthly.append({
            "purchase_month": month,
            "order_count": count_row.get("order_count"),
            "delivered_item_gmv_brl": gmv_row.get("delivered_item_gmv_brl"),
            "previous_month_gmv_brl": growth_row.get("previous_month_gmv_brl"),
            "month_over_month_growth": growth_row.get("month_over_month_growth"),
        })

    late_query = """
        WITH item_values AS (
            SELECT order_id, SUM(price) AS item_gmv
            FROM order_items GROUP BY order_id
        ), eligible AS (
            SELECT o.order_id,
                   o.order_delivered_customer_date > o.order_estimated_delivery_date AS is_late,
                   iv.item_gmv
            FROM orders o LEFT JOIN item_values iv USING (order_id)
            WHERE o.order_status = 'delivered'
              AND o.order_delivered_customer_date IS NOT NULL
              AND o.order_estimated_delivery_date IS NOT NULL
        )
        SELECT is_late, COUNT(*) AS order_count,
               ROUND(SUM(item_gmv), 2) AS item_gmv_brl,
               ROUND(AVG(item_gmv), 2) AS average_item_gmv_brl
        FROM eligible GROUP BY is_late ORDER BY is_late
    """
    late_rows = json_safe(con.execute(late_query).fetchdf().to_dict(orient="records"))
    late_by_flag = {bool(row["is_late"]): row for row in late_rows}
    late = late_by_flag.get(True, {})
    on_time = late_by_flag.get(False, {})
    eligible_orders = int(late.get("order_count", 0) + on_time.get("order_count", 0))
    late_orders = int(late.get("order_count", 0))
    late_gmv = float(late.get("item_gmv_brl", 0))

    question_records = []
    for question in questions_frame.to_dict(orient="records"):
        candidate = candidates[question["id"]]
        candidate_text = candidate["candidate_sql_or_abstention"]
        candidate_result = []
        candidate_error = None
        if question["expected"] == "answer":
            try:
                candidate_result = run_read_only(con, candidate_text)
            except Exception as exc:  # Keep failures visible in the demo.
                candidate_error = f"{type(exc).__name__}: {exc}"
        question_records.append({
            "id": question["id"],
            "question": question["question"],
            "expected": question["expected"],
            "candidate_sql_or_abstention": candidate_text,
            "candidate_result": candidate_result,
            "reference_result": reference_map.get(question["id"], []),
            "correct": str(candidate["correct"]).lower() == "true",
            "detail": candidate["detail"],
            "why_abstain": question["why_abstain"],
            "candidate_error": candidate_error,
        })

    delivered_orders = int(answer(reference_map, "Q02")[0]["delivered_orders"])
    total_orders = int(sum(row["order_count"] for row in statuses))
    delivered_gmv = round(
        sum(row["delivered_item_gmv_brl"] for row in answer(reference_map, "Q04")), 2
    )
    review_rows = answer(reference_map, "Q16")
    review_by_delivery = {row["delivery_group"]: row for row in review_rows}

    bundle = {
        "metadata": {
            "dataset": "Olist Brazilian ecommerce public dataset",
            "period": "2016–2018; final months are incomplete",
            "currency": "BRL",
            "generated_from": "local public CSVs; aggregate results only",
        },
        "metrics": {
            "total_orders": total_orders,
            "delivered_orders": delivered_orders,
            "delivered_item_gmv_brl": delivered_gmv,
            "average_item_value_per_delivered_order_brl": answer(reference_map, "Q05")[0]["average_item_value_brl"],
            "cancellation_rate": answer(reference_map, "Q12")[0]["cancellation_rate"],
            "eligible_delivered_orders_with_dates": eligible_orders,
            "late_orders": late_orders,
            "late_delivery_rate": round(late_orders / eligible_orders, 4) if eligible_orders else None,
            "late_orders_item_gmv_brl": late_gmv,
            "late_order_average_item_gmv_brl": late.get("average_item_gmv_brl"),
            "late_orders_cut_in_half": late_orders // 2,
            "half_late_orders_item_gmv_brl": round(late_gmv / 2, 2),
            "average_review_late": review_by_delivery.get("Late", {}).get("average_review_score"),
            "average_review_on_time": review_by_delivery.get("On time", {}).get("average_review_score"),
            "repeat_customer_share": answer(reference_map, "Q20")[0]["repeat_customer_share"],
            "top_decile_seller_gmv_share": answer(reference_map, "Q18")[0]["top_decile_gmv_share"],
        },
        "tables": {
            "orders_by_status": statuses,
            "monthly": monthly,
            "top_customer_states": answer(reference_map, "Q06"),
            "top_categories_by_gmv": answer(reference_map, "Q07"),
            "freight_ratio_by_category": answer(reference_map, "Q08"),
            "freight_ratio_by_state": answer(reference_map, "Q09"),
            "payment_type_share": answer(reference_map, "Q10"),
            "late_rate_by_state": answer(reference_map, "Q14"),
            "average_days_late_by_state": answer(reference_map, "Q15"),
            "reviews_by_delivery": review_rows,
            "top_sellers_by_gmv": answer(reference_map, "Q17"),
            "sellers_by_state": answer(reference_map, "Q19"),
            "customer_order_frequency": answer(reference_map, "Q21"),
        },
        "agent": {
            "kind": "fixed benchmark replay; no external LLM/API call",
            "accuracy": {"overall": 17 / 30, "answerable": 11 / 24, "abstentions": 6 / 6},
            "questions": question_records,
        },
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size:,} bytes)")
    print(f"{total_orders:,} orders; {delivered_orders:,} delivered; {late_orders:,}/{eligible_orders:,} late with dates.")
    print(f"Benchmark: {len(question_records)} questions; {sum(q['correct'] for q in question_records)}/30 matched.")


if __name__ == "__main__":
    main()
