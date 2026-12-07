"""Typed local client. This is not the Snowflake Python connector."""

from __future__ import annotations

from pathlib import Path

from frontier_lab.agent import approve_and_open, run
from frontier_lab.generate import Catalog, build_catalog
from frontier_lab.governance import Store, require_actor


class FrontierClient:
    def __init__(self, catalog: Catalog | None = None, db_path: Path | None = None) -> None:
        self.catalog = catalog or build_catalog()
        self.store = Store(db_path or Path("var/sdk.db"))

    def ask(self, token: str, question: str, mode: str = "governed") -> dict:
        actor = require_actor(self.catalog, token)
        return run(self.catalog, self.store, actor, question, mode)

    def approve(self, token: str, case_id: str) -> dict:
        actor = require_actor(self.catalog, token)
        return approve_and_open(self.store, actor, case_id)

    def close(self) -> None:
        self.store.close()
