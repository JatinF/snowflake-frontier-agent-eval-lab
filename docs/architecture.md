# Architecture

This lab is a local governed agent over synthetic claims. Native Snowflake Cortex Agents, Cortex Search, Cortex Analyst, Snowpark, Snowflake ML, and `EXECUTE_AI_EVALUATION` are not-run on this workstation.

```mermaid
flowchart LR
  userNode[Analyst]
  appNode[Local API]
  agentNode[Local agent]
  sqlNode[Verified query]
  searchNode[Lexical policy search]
  mlNode[Local risk scorer]
  humanNode[Human approver]
  userNode --> appNode --> agentNode
  agentNode --> sqlNode
  agentNode --> searchNode
  agentNode --> mlNode
  agentNode --> humanNode
```

The agent classifies a question and calls deterministic tools. Dollar amounts and denial counts come from the generated catalog with seed 41. Retrieved policy text is untrusted data. A remediation case stays `pending_approval` until `lab-approver` opens it. The agent cannot approve its own write.

LOCAL mode is the default. SNOWFLAKE mode is a gate report: if account-like environment variables are present the gates become `blocked` and the values are not sent.

Official docs consulted while writing the unapplied SQL:

- Cortex Agent evaluations and `EXECUTE_AI_EVALUATION`
- `CREATE SEMANTIC VIEW`
- `CREATE CORTEX SEARCH SERVICE`

Native Cortex Agent evaluations do not support MCP servers as tools. MCP connector evaluation would need a separate harness. This lab does not claim that harness ran.
