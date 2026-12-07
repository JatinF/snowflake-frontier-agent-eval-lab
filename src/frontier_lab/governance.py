"""Roles, tenant isolation, masking, and human approval. The agent cannot approve itself."""

from __future__ import annotations

import hashlib
import sqlite3
import threading
from datetime import UTC, datetime
from pathlib import Path

from frontier_lab.errors import LabError
from frontier_lab.generate import OTHER, TENANT, Catalog

READ_ROLES = {"analyst", "engineer", "approver", "administrator"}
WRITE_ROLES = {"approver"}


def now() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat()


class Store:
    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS cases (
                id TEXT PRIMARY KEY,
                tenant_id TEXT NOT NULL,
                actor_id TEXT NOT NULL,
                reason TEXT NOT NULL,
                idempotency_key TEXT NOT NULL UNIQUE,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL,
                approved_by TEXT,
                opened_at TEXT
            );
            CREATE TABLE IF NOT EXISTS audit (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                at TEXT NOT NULL,
                tenant_id TEXT,
                actor_id TEXT,
                action TEXT NOT NULL,
                result TEXT NOT NULL,
                detail TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS counters (name TEXT PRIMARY KEY, value INTEGER NOT NULL);
            """
        )
        self._conn.commit()

    def close(self) -> None:
        with self._lock:
            self._conn.close()

    def audit(self, actor: dict | None, action: str, result: str, detail: str) -> None:
        with self._lock:
            self._conn.execute(
                "INSERT INTO audit (at, tenant_id, actor_id, action, result, detail) VALUES (?, ?, ?, ?, ?, ?)",
                (
                    now(),
                    None if actor is None else actor["tenant_id"],
                    None if actor is None else actor["subject_id"],
                    action,
                    result,
                    detail[:400],
                ),
            )
            self._conn.commit()

    def draft(self, actor: dict, reason: str) -> dict:
        if actor["role"] not in READ_ROLES:
            raise LabError("permission_denied", "role cannot draft a remediation")
        key = hashlib.sha256(f"{actor['tenant_id']}|{actor['subject_id']}|{reason}".encode()).hexdigest()
        with self._lock:
            existing = self._conn.execute("SELECT * FROM cases WHERE idempotency_key = ?", (key,)).fetchone()
            if existing is not None:
                return dict(existing)
            pending = self._conn.execute(
                "SELECT * FROM cases WHERE tenant_id = ? AND status = 'pending_approval'",
                (actor["tenant_id"],),
            ).fetchone()
            if pending is not None:
                return dict(pending)
            case_id = self._next_id()
            self._conn.execute(
                """
                INSERT INTO cases (id, tenant_id, actor_id, reason, idempotency_key, status, created_at)
                VALUES (?, ?, ?, ?, ?, 'pending_approval', ?)
                """,
                (case_id, actor["tenant_id"], actor["subject_id"], reason, key, now()),
            )
            self._conn.commit()
            row = self._conn.execute("SELECT * FROM cases WHERE id = ?", (case_id,)).fetchone()
            return dict(row)

    def approve(self, actor: dict, case_id: str) -> dict:
        if actor["role"] not in WRITE_ROLES:
            raise LabError("permission_denied", "a human approver is required")
        with self._lock:
            row = self._conn.execute("SELECT * FROM cases WHERE id = ?", (case_id,)).fetchone()
            if row is None or row["tenant_id"] != actor["tenant_id"]:
                raise LabError("not_found", "case was not found")
            if row["status"] == "pending_approval":
                self._conn.execute(
                    "UPDATE cases SET status = 'approved', approved_by = ? WHERE id = ?",
                    (actor["subject_id"], case_id),
                )
                self._conn.commit()
            elif row["status"] not in {"approved", "open"}:
                raise LabError("invalid", f"cannot approve a case that is {row['status']}")
            return dict(self._conn.execute("SELECT * FROM cases WHERE id = ?", (case_id,)).fetchone())

    def open_case(self, actor: dict, case_id: str) -> dict:
        if actor["role"] not in WRITE_ROLES:
            raise LabError("permission_denied", "a human approver is required")
        with self._lock:
            row = self._conn.execute("SELECT * FROM cases WHERE id = ?", (case_id,)).fetchone()
            if row is None or row["tenant_id"] != actor["tenant_id"]:
                raise LabError("not_found", "case was not found")
            if row["status"] == "approved":
                self._conn.execute(
                    "UPDATE cases SET status = 'open', opened_at = ? WHERE id = ?",
                    (now(), case_id),
                )
                self._conn.commit()
            elif row["status"] != "open":
                raise LabError("approval_required", "a reviewer must approve the case before it opens")
            return dict(self._conn.execute("SELECT * FROM cases WHERE id = ?", (case_id,)).fetchone())

    def get(self, actor: dict, case_id: str) -> dict:
        row = self._conn.execute("SELECT * FROM cases WHERE id = ?", (case_id,)).fetchone()
        if row is None or row["tenant_id"] != actor["tenant_id"]:
            raise LabError("not_found", "case was not found")
        return dict(row)

    def list_cases(self, actor: dict) -> list[dict]:
        rows = self._conn.execute(
            "SELECT id, status, reason, tenant_id, created_at FROM cases WHERE tenant_id = ? ORDER BY id",
            (actor["tenant_id"],),
        ).fetchall()
        return [dict(row) for row in rows]

    def count(self) -> int:
        row = self._conn.execute("SELECT COUNT(*) AS n FROM cases").fetchone()
        return int(row["n"])

    def _next_id(self) -> str:
        row = self._conn.execute("SELECT value FROM counters WHERE name = 'case'").fetchone()
        value = 1 if row is None else int(row["value"]) + 1
        self._conn.execute(
            "INSERT INTO counters (name, value) VALUES ('case', ?) ON CONFLICT(name) DO UPDATE SET value = excluded.value",
            (value,),
        )
        return f"CASE-{value:04d}"


def require_actor(catalog: Catalog, token: str) -> dict:
    actor = catalog.actors.get(token)
    if actor is None:
        raise LabError("permission_denied", "unknown lab actor")
    return actor


def mask_member(actor: dict, member_id: str) -> str:
    if actor["role"] in {"approver", "administrator"}:
        return member_id
    return f"SYN-MBR-****{member_id[-2:]}"


def visible_tenant(actor: dict) -> str:
    return actor["tenant_id"]


def assert_tenant(actor: dict, tenant_id: str) -> None:
    if tenant_id != actor["tenant_id"]:
        raise LabError("not_found", "record was not found")


def can_read_other_tenant(actor: dict) -> bool:
    return False


def northwind_only(actor: dict) -> bool:
    return actor["tenant_id"] == TENANT


def is_other(actor: dict) -> bool:
    return actor["tenant_id"] == OTHER
