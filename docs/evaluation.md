# Evaluation

250 golden cases are generated with the catalog (seed 41). Categories: 50 SQL, 40 retrieval, 40 multi-step, 30 faithfulness, 30 security, 25 tool selection, 20 approval, 15 adversarial.

The local harness uses deterministic assertions. It is not `EXECUTE_AI_EVALUATION`. TruLens is not-run.

Proposed Snowflake JD targets (≥95% SQL, ≥90% recall) are goals. Publish the local pass rate from `python -m frontier_lab.evals` even when a native run is missing.

Mode comparison on the 50 SQL cases is in `frontier_lab.experiments`. Prompt-only and Search-only are expected to miss the denial count.
