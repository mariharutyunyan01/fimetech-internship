# Mission 9 — ChatGPT-assisted agent accuracy report

## Test setup

A single ChatGPT-assisted candidate set was drafted from the 30 plain-English prompts and the notebook's table map. The 24 candidate SQL queries were run locally in DuckDB using the notebook's read-only query wrapper. The six questions outside the dataset's scope were answered with `ABSTAIN:` and a reason. Candidate outputs were scored against the saved reference answers; result row order is ignored, while result values and number of columns must match. No API calls or paid usage were made.

## Results

- Overall exact-result accuracy: **17/30 (56.7%)**
- Answerable-query accuracy: **11/24 (45.8%)**
- Correct abstentions: **6/6 (100.0%)**
- Candidate misses: **Q09, Q10, Q12, Q13, Q14, Q15, Q16, Q17, Q18, Q20, Q22, Q23, Q24**

The answerable misses mostly came from mismatched output definitions: share values were expressed as percentages instead of fractions, or expected counts/fields were omitted. This strict score is useful for finding SQL/result-shape mistakes; it does not measure business usefulness or the quality of explanations.

## Limits

This is one ChatGPT-assisted run in the current chat, not an automated LLM API integration or an independently repeated benchmark. Scores apply only to these 30 test prompts and the supplied reference answers. Mission 9's automated agent integration remains a separate step if the mentor requires a coded API/local-model agent.

Detailed questions, candidate SQL/abstentions, and per-question scores are in `mission9_chatgpt_accuracy_report.csv`.
