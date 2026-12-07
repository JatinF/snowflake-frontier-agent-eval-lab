# ADR 0001 Local-first Cortex stand-in

Date: 2026-11-23

Decision: run a deterministic local agent and mark native Cortex not-run.

Reason: this workstation has no Snowflake account. Local tests must not be described as Cortex Agent, Cortex Search, or Cortex Analyst results.

Consequences: SQL files, Terraform, and evaluation YAML stay unapplied. Resume bullets that name Cortex as implemented wait for a recorded account run.
