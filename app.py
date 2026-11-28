"""Streamlit dashboard and benchmark-replay Olist agent prototype."""
from __future__ import annotations

import json
import re
from difflib import SequenceMatcher
from pathlib import Path

import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parent
DATA_BUNDLE = ROOT / "data" / "processed" / "mission10_dashboard.json"


st.set_page_config(
    page_title="Olist Marketplace | Fimetech Internship",
    page_icon="📦",
    layout="wide",
)


@st.cache_data(show_spinner=False)
def load_bundle(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def money(value: float | int | None) -> str:
    if value is None or pd.isna(value):
        return "—"
    return f"R$ {value:,.2f}"


def pct(value: float | int | None, digits: int = 1) -> str:
    if value is None or pd.isna(value):
        return "—"
    return f"{100 * value:.{digits}f}%"


def frame(rows: list[dict], rename: dict[str, str] | None = None) -> pd.DataFrame:
    df = pd.DataFrame(rows)
    return df.rename(columns=rename or {})


def display_table(rows: list[dict], rename: dict[str, str] | None = None) -> None:
    df = frame(rows, rename)
    if df.empty:
        st.info("No rows are available for this view.")
    else:
        st.dataframe(df, hide_index=True, use_container_width=True)


def normalize_question(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def find_question(user_text: str, cases: list[dict]) -> tuple[dict | None, float]:
    normalized = normalize_question(user_text)
    if not normalized:
        return None, 0.0
    exact = next(
        (case for case in cases if normalize_question(case["question"]) == normalized),
        None,
    )
    if exact:
        return exact, 1.0
    scored = [
        (SequenceMatcher(None, normalized, normalize_question(case["question"])).ratio(), case)
        for case in cases
    ]
    return max(scored, key=lambda pair: pair[0]) if scored else (None, 0.0)


if not DATA_BUNDLE.exists():
    st.error("The dashboard data bundle is missing.")
    st.markdown(
        "From the project folder, run `uv run python build_dashboard_data.py`. "
        "The builder reads the public Olist files in `data/raw/` and writes only "
        "small aggregate and benchmark results to `data/processed/`."
    )
    st.stop()

data = load_bundle(str(DATA_BUNDLE))
metrics = data["metrics"]
tables = data["tables"]
agent = data["agent"]
cases = agent["questions"]

st.title("Olist Marketplace Dashboard")
st.caption(
    "Fimetech internship · Mission 10 · public Olist data · "
    "product GMV is not marketplace revenue"
)

with st.sidebar:
    st.header("About this dashboard")
    st.write("Historical marketplace orders, delivery, customer, and seller patterns.")
    st.caption(data["metadata"]["period"])
    st.caption("No customer-level records or API credentials are included.")

overview_tab, delivery_tab, marketplace_tab, agent_tab = st.tabs(
    ["Overview", "Delivery & experience", "Customers & sellers", "Ask Olist"]
)

with overview_tab:
    st.subheader("Marketplace snapshot")
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Orders", f"{metrics['total_orders']:,}")
    k2.metric("Delivered", f"{metrics['delivered_orders']:,}")
    k3.metric("Delivered item GMV", money(metrics["delivered_item_gmv_brl"]))
    k4.metric(
        "Average item value / delivered order",
        money(metrics["average_item_value_per_delivered_order_brl"]),
    )

    st.markdown(
        "GMV is the value of delivered products at item price. This public dataset "
        "does not report Olist's commission revenue, operating costs, or profit."
    )
    monthly = pd.DataFrame(tables["monthly"])
    if not monthly.empty:
        monthly = monthly.set_index("purchase_month")
        chart_left, chart_right = st.columns(2)
        with chart_left:
            st.markdown("**Orders placed by month**")
            st.bar_chart(monthly[["order_count"]].dropna())
        with chart_right:
            st.markdown("**Delivered item GMV by purchase month**")
            st.line_chart(monthly[["delivered_item_gmv_brl"]].dropna())
    statuses = frame(
        tables["orders_by_status"],
        {"order_status": "Status", "order_count": "Orders"},
    )
    st.markdown("**Order status breakdown**")
    st.bar_chart(statuses.set_index("Status")[["Orders"]])

    left, right = st.columns(2)
    with left:
        st.markdown("**Top product categories by delivered item GMV**")
        display_table(
            tables["top_categories_by_gmv"],
            {"category": "Category", "item_gmv_brl": "Item GMV (BRL)"},
        )
    with right:
        st.markdown("**Payment value share**")
        display_table(
            tables["payment_type_share"],
            {
                "payment_type": "Payment type",
                "payment_value_brl": "Payment value (BRL)",
                "payment_value_share": "Share",
            },
        )

with delivery_tab:
    st.subheader("Delivery performance and customer experience")
    k1, k2, k3 = st.columns(3)
    k1.metric(
        "Late delivery rate",
        pct(metrics["late_delivery_rate"], 2),
        help="Among delivered orders with both actual and promised delivery dates.",
    )
    k2.metric(
        "Late delivered orders",
        f"{metrics['late_orders']:,} / {metrics['eligible_delivered_orders_with_dates']:,}",
    )
    k3.metric("Item GMV associated with late orders", money(metrics["late_orders_item_gmv_brl"]))

    late_review = metrics["average_review_late"]
    on_time_review = metrics["average_review_on_time"]
    st.info(
        f"Late orders averaged {late_review:.2f}/5 in review score; on-time orders "
        f"averaged {on_time_review:.2f}/5. This is an association, not proof that "
        "lateness alone caused lower scores."
    )

    st.markdown("**States with the highest observed late-delivery rates**")
    late_states = pd.DataFrame(tables["late_rate_by_state"]).sort_values(
        "late_rate", ascending=False
    ).head(10)
    if not late_states.empty:
        late_states["late_rate_pct"] = late_states["late_rate"] * 100
        st.bar_chart(late_states.set_index("customer_state")[["late_rate_pct"]])
        display_table(
            late_states.drop(columns=["late_rate"]).to_dict(orient="records"),
            {
                "customer_state": "Customer state",
                "delivered_orders": "Delivered orders",
                "late_rate_pct": "Late rate (%)",
            },
        )

    half_count = metrics["late_orders_cut_in_half"]
    half_gmv = metrics["half_late_orders_item_gmv_brl"]
    st.markdown("**Illustrative 50% reduction scenario**")
    st.write(
        f"Halving the historical count means about {half_count:,} fewer late orders. "
        f"At the same average order value, about {money(half_gmv)} in item GMV would "
        "be associated with orders shifted to on-time delivery. That is not measured "
        "revenue saved: this dataset cannot estimate how much late delivery caused "
        "refunds or lost future purchases."
    )

with marketplace_tab:
    st.subheader("Customers and seller concentration")
    k1, k2, k3 = st.columns(3)
    k1.metric("Repeat-customer share", pct(metrics["repeat_customer_share"], 1))
    k2.metric("Top 10% of sellers' share of item GMV", pct(metrics["top_decile_seller_gmv_share"], 2))
    k3.metric("Overall cancellation rate", pct(metrics["cancellation_rate"], 2))

    left, right = st.columns(2)
    with left:
        st.markdown("**Top customer states by delivered orders**")
        display_table(
            tables["top_customer_states"],
            {"customer_state": "State", "delivered_orders": "Delivered orders"},
        )
        st.markdown("**Delivered-order frequency by customer**")
        display_table(
            tables["customer_order_frequency"],
            {"order_count": "Delivered orders per customer", "customer_count": "Customers"},
        )
    with right:
        st.markdown("**Top sellers by delivered item GMV**")
        display_table(
            tables["top_sellers_by_gmv"],
            {
                "seller_id": "Seller ID",
                "seller_state": "Seller state",
                "delivered_item_gmv_brl": "Item GMV (BRL)",
            },
        )
        st.markdown("**Seller counts by state**")
        display_table(
            tables["sellers_by_state"][:10],
            {"seller_state": "Seller state", "seller_count": "Sellers"},
        )

with agent_tab:
    st.subheader("Ask Olist — benchmark replay agent")
    st.caption(
        "This no-cost prototype matches a prompt to the 30 tested questions, replays "
        "the saved ChatGPT-assisted SQL/abstention response, and compares it with the "
        "reference result. It does not generate new SQL or call an external LLM."
    )
    benchmark_questions = [case["question"] for case in cases]
    with st.form("ask_olist_form"):
        prompt = st.text_input(
            "Ask a business question",
            placeholder="For example: How many delivered orders are in the dataset?",
        )
        example = st.selectbox("Or choose one of the 30 benchmark prompts", [""] + benchmark_questions)
        submit = st.form_submit_button("Ask Olist")

    if submit:
        query_text = prompt.strip() or example
        matched, similarity = find_question(query_text, cases)
        if matched is None or similarity < 0.82:
            st.warning(
                "ABSTAIN: I could not safely match this to a validated benchmark question. "
                "Try one of the listed prompts or clarify the measure and time period."
            )
        else:
            if similarity < 1.0:
                st.caption(
                    f"Closest benchmark prompt ({similarity:.0%} text similarity): "
                    f"{matched['question']}"
                )
            st.markdown(f"**Question:** {matched['question']}")
            if matched["expected"] == "abstain":
                st.warning(matched["candidate_sql_or_abstention"])
                st.caption("Benchmark outcome: correct abstention." if matched["correct"] else "Benchmark outcome: review needed.")
            else:
                st.markdown("**Candidate SQL**")
                st.code(matched["candidate_sql_or_abstention"], language="sql")
                if matched["candidate_error"]:
                    st.error(f"The candidate query could not run: {matched['candidate_error']}")
                else:
                    st.markdown("**Candidate query result**")
                    display_table(matched["candidate_result"] or [])
                if matched["correct"]:
                    st.success("Candidate result matches the benchmark reference.")
                else:
                    st.error("Candidate result differs from the reference; do not rely on it without review.")
                    st.markdown("**Benchmark reference result**")
                    display_table(matched["reference_result"] or [])

    st.markdown("---")
    st.metric("Benchmark exact-result accuracy", f"{agent['accuracy']['overall']:.1%}")
    st.caption(
        "Answerable SQL: 11/24 (45.8%). Correct abstentions: 6/6 (100%). "
        "The benchmark is small and its score is not a production-readiness guarantee."
    )

st.divider()
st.caption(
    "Source: public Olist Brazilian ecommerce dataset. Aggregated results were "
    "generated locally; customer-level records and API credentials are not packaged."
)
