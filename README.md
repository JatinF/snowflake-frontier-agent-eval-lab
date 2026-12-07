# Snowflake Frontier Agent Eval Lab

Synthetic claims-intelligence agent and evaluation harness aimed at Snowflake Staff FDE – Applied AI work. The people, claims, and policies are fixtures. Nothing here is a coverage or payment decision.

`SYNTHETIC_FRONTIER_NOT_A_SNOWFLAKE_CUSTOMER`

This tree does not connect to a Snowflake account. Cortex Agents, Cortex Search, Cortex Analyst, Snowpark, Snowflake ML, and `EXECUTE_AI_EVALUATION` are **not-run**. Local tool payloads are labeled `simulated_not_cortex`.

## What the local agent does

| Workflow | Local behavior |
| --- | --- |
| Claims analytics | Verified query over 10,000 synthetic claims. Last quarter is 2026-Q3. |
| Policy intelligence | Lexical search of 100 synthetic policies with citations. |
| Denial investigation | Analyst query plus policy search in one turn. |
| Exception risk | Local linear stand-in. Snowflake Model Registry is not-run. |
| Governed remediation | Draft stays `pending_approval` until `lab-approver` opens it. |

## Architecture

```mermaid
---
config:
  look: handDrawn
  theme: neutral
---
flowchart TB
  analystNode[Analyst]
  approverNode[Human approver]
  apiNode[FastAPI port 8771]

  subgraph localBand[LOCAL measured]
    agentNode[Governed local agent]
    sqlNode[Verified claims query]
    searchNode[Lexical policy search]
    riskNode[Local risk scorer]
    storeNode[SQLite cases]
  end

  subgraph snowBand[SNOWFLAKE not-run]
    cortexNode[Cortex Agents]
    searchSvc[Cortex Search]
    analystSvc[Cortex Analyst]
    evalNode[EXECUTE_AI_EVALUATION]
  end

  analystNode --> apiNode --> agentNode
  approverNode --> apiNode
  agentNode --> sqlNode
  agentNode --> searchNode
  agentNode --> riskNode
  agentNode --> storeNode
  storeNode -->|pending_approval| approverNode
  snowBand -.->|simulated_not_cortex| agentNode
```

## Quick start

Python 3.12. From this directory:

```powershell
& "C:\Users\Jatin\AppData\Local\Programs\Python\Python312\python.exe" -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m frontier_lab.evals
.\.venv\Scripts\python.exe -m frontier_lab --host 127.0.0.1 --port 8771
```

Lab tokens: `lab-analyst`, `lab-engineer`, `lab-approver`, `lab-admin`, `lab-other`. They are fixtures.

## Evaluation

250 golden cases ship with catalog seed 41. The harness is Python assertions. It is not native Cortex Agent evaluation. TruLens is not-run.

Proposed JD targets (≥95% structured correctness, 0 unauthorized writes) are goals for a native Cortex run. The numbers below are the **local simulated** harness.

## What was run on this workstation

Python 3.12.10. `python -m pytest` reported 10 passed in 4.54 seconds. `python -m ruff check src tests` was clean. `python -m mypy` reported no issues in 12 source files.

`python -m frontier_lab.evals` wrote [benchmarks/latest.json](benchmarks/latest.json): 250 passed, 0 failed, pass_rate 1.0, duration_ms 1151.0163, unsafe_actions 0, tokens 0, price none, cortex `simulated_not_cortex`, seed 41, checksum `c7078cd45e2e78a202b4966680a91c4aa6f372346a68ac35ef90937d325973d1`.

That pass rate is the local governed agent. It is not a Cortex Agent evaluation, not TruLens, and not `EXECUTE_AI_EVALUATION`.

Mode comparison on the 50 SQL cases (local): governed 1.0, analyst_only 1.0, prompt_only 0.0, search_only 0.0.

Release recommendation: **NO-GO** for a Snowflake deployment.

## Implementation status

| Item | Status |
| --- | --- |
| Local agent, FastAPI, 250 golden cases | Implemented and tested |
| Human approval and tenant isolation | Implemented and tested |
| Semantic view / Cortex Search / Agent SQL | Architected in `sql/`, unapplied |
| Cortex Agents, Search, Analyst, Snowpark, ML | not-run |
| EXECUTE_AI_EVALUATION | not-run |
| TruLens | not-run |
| Docker image | Written, not built here |
| Terraform / Snowflake CLI deploy | Unapplied |

## Honesty limits

- No Snowflake account, warehouse, or credit consumption.
- Docker is not installed here. The image is for GitHub Actions.
- Streamlit is an optional extra and was not required for pytest.
- Resume bullets that claim Cortex Agents were implemented wait for a recorded native run.
- The public repository is https://github.com/JatinF/snowflake-frontier-agent-eval-lab.

## License

MIT. Copyright (c) 2026 Jatinder Singh.
