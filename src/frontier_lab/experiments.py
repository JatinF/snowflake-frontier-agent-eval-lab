"""Compare local agent modes on the SQL golden slice. Cortex is not called."""

from __future__ import annotations

import time

from frontier_lab.agent import MODES, run
from frontier_lab.generate import Catalog
from frontier_lab.governance import Store, require_actor


def compare_modes(catalog: Catalog, store: Store) -> dict:
    sql_cases = [case for case in catalog.eval_cases if case["category"] == "sql_accuracy"]
    report = {}
    for mode in MODES:
        started = time.perf_counter()
        hits = 0
        for case in sql_cases:
            actor = require_actor(catalog, str(case["actor"]))
            body = run(catalog, store, actor, str(case["query"]), mode)
            leading = catalog.facts["leading_denial_reason"]
            count = str(catalog.facts["leading_denial_count"])
            if leading in body["answer"] and count in body["answer"]:
                hits += 1
        report[mode] = {
            "sql_cases": len(sql_cases),
            "exact_reason_and_count": hits,
            "rate": round(hits / len(sql_cases), 4) if sql_cases else 0.0,
            "duration_ms": round((time.perf_counter() - started) * 1000, 4),
            "cortex": "simulated_not_cortex",
        }
    return report
