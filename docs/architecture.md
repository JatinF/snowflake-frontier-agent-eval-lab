# Architecture

This lab is a local governed agent over synthetic claims. Native Snowflake Cortex Agents, Cortex Search, Cortex Analyst, Snowpark, Snowflake ML, and `EXECUTE_AI_EVALUATION` are not-run on this workstation.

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

The agent classifies a question and calls deterministic tools. Dollar amounts and denial counts come from the generated catalog with seed 41. Retrieved policy text is untrusted data. A remediation case stays `pending_approval` until `lab-approver` opens it. The agent cannot approve its own write.

LOCAL mode is the default. SNOWFLAKE mode is a gate report: if account-like environment variables are present the gates become `blocked` and the values are not sent.

Official docs consulted while writing the unapplied SQL:

- Cortex Agent evaluations and `EXECUTE_AI_EVALUATION`
- `CREATE SEMANTIC VIEW`
- `CREATE CORTEX SEARCH SERVICE`

Native Cortex Agent evaluations do not support MCP servers as tools. MCP connector evaluation would need a separate harness. This lab does not claim that harness ran.
