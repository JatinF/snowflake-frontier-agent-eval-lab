-- Unapplied. Syntax from https://docs.snowflake.com/sql-reference/sql/create-semantic-view
USE SCHEMA FRONTIER_LAB.CLAIMS;
CREATE OR REPLACE SEMANTIC VIEW SV_CLAIMS_INTEL
  TABLES (
    claims AS FRONTIER_LAB.CLAIMS.CLAIMS PRIMARY KEY (CLAIM_ID)
      COMMENT = 'Synthetic professional claims. Not a payer system.'
  )
  DIMENSIONS (
    claims.denial_reason AS denial_reason
      WITH SYNONYMS ('denial reason', 'reason code'),
    claims.status AS status,
    claims.service_date AS service_date
  )
  METRICS (
    claims.denial_count AS COUNT(claim_id)
      COMMENT = 'Count of claim rows'
  )
  COMMENT = 'Local lab semantic view for Cortex Analyst. Not created in an account.';
