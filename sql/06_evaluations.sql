-- Unapplied. Native Cortex Agent evaluations do not support MCP tools.
-- Docs: https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents-evaluations
-- CALL EXECUTE_AI_EVALUATION(
--   'START',
--   OBJECT_CONSTRUCT('run_name', 'local-lab-not-run'),
--   '@FRONTIER_LAB.CLAIMS.EVAL_STAGE/agent_evaluation_config.yaml'
-- );
SELECT 'NOT RUN: EXECUTE_AI_EVALUATION requires a Snowflake account';
