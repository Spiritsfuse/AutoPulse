"""AutoPulse FastAPI Server: POST /process, Landing (/), and Advisor Cockpit (/app)."""
import json
import os
import time
from pathlib import Path
from typing import Any, Dict, List

from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse

# Load local .env only for unset vars (Docker/grader env vars always take precedence)
_env_path = Path(__file__).resolve().parent.parent / ".env"
if _env_path.exists():
    for _line in _env_path.read_text(encoding="utf-8-sig").splitlines():
        _line = _line.strip()
        if _line and not _line.startswith("#") and "=" in _line:
            _k, _v = _line.split("=", 1)
            os.environ.setdefault(_k.strip(), _v.strip().strip('"').strip("'"))

from pipeline import process_thread
from tools_client import MockToolsClient

app = FastAPI(title="AutoPulse Service Desk Agent")
STATIC_DIR = Path(__file__).parent / "static"
DEV_THREADS_DIR = Path(__file__).resolve().parent.parent / "dev" / "labelled" / "threads"

# In-memory store for the Service Advisor Cockpit (/app)
COCKPIT_STORE: Dict[str, Dict[str, Any]] = {}
ADVISOR_ACTIONS: Dict[str, str] = {}


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/")
async def landing():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/app")
async def cockpit():
    return FileResponse(STATIC_DIR / "app.html")


@app.post("/process")
async def process(thread: Dict[str, Any]):
    t0 = time.perf_counter()
    tools = MockToolsClient()
    result = await process_thread(thread, tools)
    latency_ms = round((time.perf_counter() - t0) * 1000)

    tid = thread["thread_id"]
    COCKPIT_STORE[tid] = {
        "thread": thread,
        "ticket": result["ticket"],
        "meta": result["meta"],
        "latency_ms": latency_ms,
        "advisor_action": ADVISOR_ACTIONS.get(tid),
    }
    return JSONResponse(result["ticket"])


@app.get("/api/tickets")
async def list_tickets():
    items = list(COCKPIT_STORE.values())
    # Sort urgent / escalated first
    prio = {"high": 0, "medium": 1, "low": 2}
    items.sort(key=lambda x: (0 if x["ticket"]["escalation"]["escalate"] else 1, prio.get(x["ticket"]["urgency"], 2)))
    return {"items": items}


@app.post("/api/tickets/{thread_id}/action")
async def record_action(thread_id: str, body: Dict[str, str]):
    action = body.get("action", "acknowledged")
    ADVISOR_ACTIONS[thread_id] = action
    if thread_id in COCKPIT_STORE:
        COCKPIT_STORE[thread_id]["advisor_action"] = action
    return {"ok": True, "thread_id": thread_id, "action": action}


@app.post("/api/demo/seed")
async def seed_demo():
    """Process first 5 dev threads into the cockpit for quick live demo."""
    if not DEV_THREADS_DIR.exists():
        return {"ok": False, "reason": "dev threads folder not mounted"}
    files = sorted(DEV_THREADS_DIR.glob("*.json"))[:5]
    tools = MockToolsClient()
    processed: List[str] = []
    for f in files:
        thread = json.loads(f.read_text(encoding="utf-8"))
        t0 = time.perf_counter()
        result = await process_thread(thread, tools)
        tid = thread["thread_id"]
        COCKPIT_STORE[tid] = {
            "thread": thread,
            "ticket": result["ticket"],
            "meta": result["meta"],
            "latency_ms": round((time.perf_counter() - t0) * 1000),
            "advisor_action": ADVISOR_ACTIONS.get(tid),
        }
        processed.append(tid)
    return {"ok": True, "processed": processed}
