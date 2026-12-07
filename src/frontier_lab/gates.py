"""Native Snowflake and hosted services stay not-run unless a real call is recorded."""

from __future__ import annotations

import os

from frontier_lab import NOTICE

GATES = (
    "snowflake-account",
    "cortex-agents",
    "cortex-search",
    "cortex-analyst",
    "snowpark",
    "snowflake-ml",
    "execute-ai-evaluation",
    "docker-local",
    "hosted-llm",
    "trulens-hosted",
)

_CRED_KEYS = (
    "SNOWFLAKE_ACCOUNT",
    "SNOWFLAKE_USER",
    "SNOWFLAKE_PASSWORD",
    "SNOWFLAKE_PRIVATE_KEY",
    "SNOWFLAKE_TOKEN",
)


def status() -> dict[str, str]:
    creds = any(os.environ.get(key) for key in _CRED_KEYS)
    report = {name: "not-run" for name in GATES}
    if creds:
        for name in GATES:
            if name.startswith(("cortex", "snowflake")) or name in {"snowpark", "execute-ai-evaluation"}:
                report[name] = "blocked"
    report["notice"] = NOTICE
    report["credentials_sent"] = "false"
    report["blocker"] = (
        "environment variables named like Snowflake credentials are set; this lab does not send them"
        if creds
        else "no Snowflake account is configured on this workstation"
    )
    return report
