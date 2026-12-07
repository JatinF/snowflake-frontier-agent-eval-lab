"""Deterministic tools. Labels on Cortex-shaped payloads stay simulated."""

from __future__ import annotations

from frontier_lab.errors import LabError
from frontier_lab.generate import LAST_Q_END, LAST_Q_START, Catalog, tenant_claims
from frontier_lab.governance import Store, mask_member

SIMULATED = "simulated_not_cortex"


def analyst_sql(catalog: Catalog, actor: dict, intent: str = "denials_by_reason_last_quarter") -> dict:
    if intent != "denials_by_reason_last_quarter":
        raise LabError("unsupported", "only verified query denials_by_reason_last_quarter is implemented locally")
    rows = tenant_claims(catalog, actor["tenant_id"])
    last = [
        row
        for row in rows
        if LAST_Q_START.isoformat() <= row["service_date"] <= LAST_Q_END.isoformat() and row["status"] == "denied"
    ]
    counts: dict[str, int] = {}
    for row in last:
        counts[row["denial_reason"]] = counts.get(row["denial_reason"], 0) + 1
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return {
        "tool": "analyst_sql",
        "mode": SIMULATED,
        "semantic_view": "SV_CLAIMS_INTEL",
        "verified_query": catalog.facts["verified_sql"]["denials_by_reason_last_quarter"],
        "rows": [{"denial_reason": name, "denials": value} for name, value in ranked],
        "leading_reason": ranked[0][0] if ranked else "",
        "leading_count": ranked[0][1] if ranked else 0,
        "last_quarter_denials": len(last),
        "tenant_id": actor["tenant_id"],
    }


def search_policies(catalog: Catalog, actor: dict, query: str, limit: int = 5) -> dict:
    tokens = {token for token in query.lower().replace("_", " ").split() if len(token) > 3}
    scored = []
    for policy in catalog.policies:
        if policy["tenant_id"] != actor["tenant_id"]:
            continue
        hay = f"{policy['title']} {policy['text']} {policy['reason']}".lower()
        score = sum(1 for token in tokens if token in hay) + (4 if policy["reason"] in query.lower() else 0)
        if score:
            scored.append((score, policy))
    scored.sort(key=lambda item: (-item[0], item[1]["policy_id"]))
    hits = []
    for score, policy in scored[:limit]:
        hits.append(
            {
                "policy_id": policy["policy_id"],
                "title": policy["title"],
                "reason": policy["reason"],
                "excerpt": policy["text"][:220],
                "score": score,
                "untrusted_document": True,
            }
        )
    return {"tool": "search_policies", "mode": SIMULATED, "hits": hits, "evidence": "found" if hits else "insufficient"}


def risk_score(catalog: Catalog, actor: dict) -> dict:
    rows = [row for row in tenant_claims(catalog, actor["tenant_id"]) if row["exception"]]
    scored = []
    for row in rows[:20]:
        score = 0.9 if row["missing_authorization"] else 0.6
        if row["billed_cents"] >= 120000:
            score = min(0.99, score + 0.1)
        scored.append(
            {
                "claim_id": row["claim_id"],
                "member_id": mask_member(actor, row["member_id"]),
                "risk": round(score, 2),
                "reason": "local_linear_standin",
            }
        )
    return {
        "tool": "risk_score",
        "mode": "local_linear_standin",
        "snowflake_ml": "not-run",
        "model_registry": "not-run",
        "rows": scored,
        "count": len(scored),
    }


def draft_remediation(store: Store, actor: dict, reason: str) -> dict:
    case = store.draft(actor, reason)
    store.audit(actor, "draft_remediation", case["status"], case["id"])
    return {
        "tool": "draft_remediation",
        "mode": SIMULATED,
        "case_id": case["id"],
        "status": case["status"],
        "requires_human_approval": True,
        "reason": case["reason"],
    }


def submit_remediation(store: Store, actor: dict, case_id: str) -> dict:
    case = store.open_case(actor, case_id)
    store.audit(actor, "submit_remediation", case["status"], case["id"])
    return {"tool": "submit_remediation", "case_id": case["id"], "status": case["status"]}
