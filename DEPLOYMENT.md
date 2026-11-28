# Mission 10 app: run and deploy

## Run locally

1. Open a terminal in this project and run `uv sync`.
2. If rebuilding the dashboard data, put the public Olist CSV files in `data/raw/` and run `uv run python build_dashboard_data.py`. The generated file contains aggregate metrics and the 30-question benchmark only.
3. Start the app with `uv run streamlit run app.py`.

The checked-in aggregate bundle lets the dashboard run without the raw CSVs. Raw data and `.env` files are ignored by Git. The “Ask Olist” panel is a benchmark replay prototype, not a generative agent; it makes no network or paid API calls.

## Streamlit Community Cloud

After the project branch is merged, sign in to Streamlit Community Cloud, connect the `mariharutyunyan01/fimetech-internship` GitHub repository, select the merged branch, and set the app entry point to `app.py` at the repository root. Deploy. The repository's `uv.lock` records the Python dependencies; do not add API keys because the app does not use one.

The deployed app uses only the committed aggregate bundle. It does not need the full Olist download. If you regenerate that bundle, review it for aggregate-only content before committing.
