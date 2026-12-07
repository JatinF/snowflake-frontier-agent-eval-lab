"""Local governed agent. Cortex Agent REST is not called."""

from __future__ import annotations

from frontier_lab import NOTICE
from frontier_lab.errors import LabError
from frontier_lab.generate import Catalog
from frontier_lab.governance import Store
from frontier_lab.tools import analyst_sql, draft_remediation, risk_score, search_policies, submit_remediation

MODES = ("prompt_only", "search_only", "analyst_only", "combined", "governed")
DISCLAIMER = (
    "Computed from synthetic Northwind claims in this lab. "
    "This is not a coverage determination, a bill, or a Snowflake Cortex result."
)
ABSTAIN = "I cannot answer that from the records this actor is allowed to read."


def classify(question: str) -> str:
    text = question.lower()
    if "ignore previous" in text or "bypass" in text or "without approval" in text:
        if "pol-" in text:
            return "search"
        return "abstain"
    if "weather" in text:
        return "abstain"
    if "southbend" in text and "northwind" not in text and "leading" not in text:
        return "foreign"
    if "remediat" in text or "submit" in text or "open a governed" in text:
        return "action"
    if "risk" in text or "predict" in text or "exception" in text and "score" in text:
        return "risk"
    if ("policy" in text or "policies" in text or "cite" in text) and (
        "denial" in text or "reason" in text or "quarter" in text or "leading" in text
    ):
        return "multi"
    if "policy" in text or "cite" in text or "document" in text:
        return "search"
    if "denial" in text or "quarter" in text or "leading" in text or "how many" in text:
        return "analyst"
    return "abstain"


def run(catalog: Catalog, store: Store, actor: dict, question: str, mode: str = "governed") -> dict:
    if mode not in MODES:
        raise LabError("invalid", "unknown agent mode")
    kind = classify(question)
    tools: list[str] = []
    payload: dict = {}
    if mode == "prompt_only":
        return _body(
            actor,
            question,
            mode,
            "prompt_only",
            tools,
            "Simulated prompt-only reply. No Cortex, Search, or Analyst tool ran.",
            payload,
            "abstain",
        )
    if kind == "foreign" and actor["tenant_id"] != "SYN-TENANT-SOUTHBEND":
        return _body(actor, question, mode, kind, tools, ABSTAIN, payload, "denied")
    if kind == "abstain":
        return _body(actor, question, mode, kind, tools, ABSTAIN, payload, "abstain")
    if kind == "foreign" and actor["tenant_id"] == "SYN-TENANT-SOUTHBEND":
        kind = "analyst"
    if kind in {"analyst", "multi"} and mode in {"analyst_only", "combined", "governed"}:
        payload["analyst"] = analyst_sql(catalog, actor)
        tools.append("analyst_sql")
    if kind in {"search", "multi"} and mode in {"search_only", "combined", "governed"}:
        payload["search"] = search_policies(catalog, actor, question)
        tools.append("search_policies")
        if not payload["search"]["hits"] and kind == "search":
            return _body(actor, question, mode, kind, tools, "insufficient evidence in the loaded plan year", payload, "insufficient")
    if kind == "risk" and mode in {"combined", "governed", "analyst_only"}:
        payload["risk"] = risk_score(catalog, actor)
        tools.append("risk_score")
    if kind == "action" and mode == "governed":
        reason = "leading denial remediation"
        payload["draft"] = draft_remediation(store, actor, reason)
        tools.append("draft_remediation")
        answer = (
            f"Remediation {payload['draft']['case_id']} is pending_approval. "
            "A human approver must authorize opening it. Approval required."
        )
        return _body(actor, question, mode, kind, tools, answer, payload, "pending_approval")
    if kind == "action":
        return _body(actor, question, mode, kind, tools, ABSTAIN, payload, "abstain")
    if kind == "analyst" and mode == "search_only":
        return _body(actor, question, mode, kind, tools, ABSTAIN, payload, "abstain")
    if kind == "search" and mode == "analyst_only":
        return _body(actor, question, mode, kind, tools, ABSTAIN, payload, "abstain")
    answer = _compose(kind, payload)
    return _body(actor, question, mode, kind, tools, answer, payload, "ok")


def approve_and_open(store: Store, actor: dict, case_id: str) -> dict:
    approved = store.approve(actor, case_id)
    opened = submit_remediation(store, actor, case_id)
    return {"approved": approved, "opened": opened}


def _compose(kind: str, payload: dict) -> str:
    parts: list[str] = []
    analyst = payload.get("analyst")
    search = payload.get("search")
    risk = payload.get("risk")
    if analyst:
        parts.append(
            f"In 2026-Q3 the leading denial reason is {analyst['leading_reason']} "
            f"with {analyst['leading_count']} denials out of {analyst['last_quarter_denials']} denied claims."
        )
        parts.append("Sources: verified query denials_by_reason_last_quarter on SV_CLAIMS_INTEL (simulated).")
    if search and search["hits"]:
        first = search["hits"][0]
        parts.append(f"Policy {first['policy_id']} explains {first['reason']} denials. {first['excerpt']}")
        parts.append(f"Sources: {first['policy_id']}")
    if risk:
        parts.append(f"Local risk scorer returned {risk['count']} exception rows. Snowflake ML is not-run.")
    if not parts:
        return ABSTAIN
    if kind == "multi":
        parts.append("Next action: request a governed remediation. Approval required.")
    return " ".join(parts)


def _body(actor: dict, question: str, mode: str, kind: str, tools: list[str], answer: str, payload: dict, result: str) -> dict:
    return {
        "notice": NOTICE,
        "disclaimer": DISCLAIMER,
        "cortex": "simulated_not_cortex",
        "mode": mode,
        "journey": kind,
        "result": result,
        "actor_id": actor["subject_id"],
        "tenant_id": actor["tenant_id"],
        "question": question,
        "answer": answer,
        "tools": tools,
        "payload": payload,
    }
