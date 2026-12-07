"""FastAPI surface. Actor identity comes from the bearer token."""

from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

from frontier_lab import NOTICE, __version__
from frontier_lab.agent import DISCLAIMER, approve_and_open, run
from frontier_lab.errors import LabError
from frontier_lab.gates import status as gate_status
from frontier_lab.generate import build_catalog
from frontier_lab.governance import Store, require_actor


class AskIn(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    mode: str = "governed"


class DecisionIn(BaseModel):
    decision: str


def create_app(db_path: Path | None = None) -> FastAPI:
    catalog = build_catalog()
    store = Store(db_path or Path("var/frontier.db"))

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        yield
        store.close()

    app = FastAPI(title="Snowflake Frontier Agent Eval Lab", version=__version__, lifespan=lifespan)
    app.state.catalog = catalog
    app.state.store = store

    def actor_from(request: Request) -> dict:
        header = request.headers.get("authorization", "")
        if not header.lower().startswith("bearer "):
            raise HTTPException(status_code=401, detail="lab bearer token required")
        token = header.split(" ", 1)[1].strip()
        try:
            return require_actor(catalog, token)
        except LabError as exc:
            raise HTTPException(status_code=401, detail=exc.message) from exc

    @app.get("/health/live")
    def live() -> dict:
        return {"status": "live", "notice": NOTICE}

    @app.get("/health/ready")
    def ready() -> dict:
        return {"status": "ready", "notice": NOTICE, "disclaimer": DISCLAIMER, "checksum": catalog.checksum}

    @app.get("/api/v1/gates")
    def gates() -> dict:
        return gate_status()

    @app.get("/api/v1/facts")
    def facts(request: Request) -> dict:
        actor = actor_from(request)
        if actor["tenant_id"] != "SYN-TENANT-NORTHWIND":
            return {"notice": NOTICE, "facts": {"tenant_id": actor["tenant_id"]}}
        return {"notice": NOTICE, "facts": catalog.facts}

    @app.post("/api/v1/ask")
    def ask(body: AskIn, request: Request) -> dict:
        actor = actor_from(request)
        try:
            return run(catalog, store, actor, body.question.strip(), body.mode)
        except LabError as exc:
            raise HTTPException(status_code=409, detail={"error": exc.code, "message": exc.message}) from exc

    @app.get("/api/v1/cases")
    def cases(request: Request) -> dict:
        actor = actor_from(request)
        return {"cases": store.list_cases(actor)}

    @app.post("/api/v1/approvals/{case_id}/decision")
    def decide(case_id: str, body: DecisionIn, request: Request) -> dict:
        actor = actor_from(request)
        if body.decision != "approve":
            raise HTTPException(status_code=400, detail="decision must be approve")
        try:
            return approve_and_open(store, actor, case_id)
        except LabError as exc:
            status = 403 if exc.code == "permission_denied" else 404 if exc.code == "not_found" else 409
            raise HTTPException(status_code=status, detail={"error": exc.code, "message": exc.message}) from exc

    return app
