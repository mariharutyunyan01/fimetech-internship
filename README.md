# Fimetech internship project

A learning project for the Olist marketplace case. Start with the notebook in `notebooks/` and keep analysis explanations in your own words.

## Mission 10 dashboard

The Streamlit app presents the project's marketplace, delivery, customer, seller, and wrap-up findings. Its “Ask Olist” panel is a fixed benchmark replay: it matches a prompt against the 30 Mission 9 questions and shows the saved SQL/abstention and reference result. It does not generate SQL or call an LLM/API.

To run locally, see [`DEPLOYMENT.md`](DEPLOYMENT.md). The app reads the aggregate bundle at `data/processed/mission10_dashboard.json`; raw CSVs and credentials are not committed.

The internship wrap-up, profession answers, and final question log are in [`reports/final_question_log.md`](reports/final_question_log.md). The Mission 10 analysis is in [`reports/mission10_wrap_up.md`](reports/mission10_wrap_up.md).

## Open the first notebook

1. Open this folder in VS Code.
2. Open `notebooks/01_hello_pandas.ipynb`.
3. If asked, choose the project Python environment in `.venv` as the notebook kernel.
4. Run the code cell and confirm the small orders table appears.

## Project environment

The Python dependencies are recorded in `pyproject.toml` and `uv.lock`. In a new terminal opened after installing `uv`, run `uv sync` to prepare or refresh the environment. Use public or anonymized data only; never add company credentials or private data here.
