"""AutoPulse FastAPI Server: POST /process, Landing (/), Advisor Cockpit (/app), and session-isolated workflow APIs."""
import asyncio
import copy
import json
import os
import time
from collections import OrderedDict
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, Header
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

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
ROOT_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = Path(__file__).parent / "static"
DEV_THREADS_DIR = ROOT_DIR / "dev" / "labelled" / "threads"
EVAL_OUT_DIR = ROOT_DIR / "eval" / "outputs"
CUSTOMERS_PATH = ROOT_DIR / "mock-tools" / "data" / "customers.json"

MAX_SESSIONS = 60
INTENT_LABELS = {
    "service_booking": "Service Booking", "reschedule": "Change Appointment", "cancel": "Cancel Booking",
    "pickup_drop": "Car Pickup & Drop", "complaint": "Customer Complaint", "insurance_renewal": "Insurance Renewal",
    "payment_query": "Billing / Payment Question", "status_query": "Car Status Check", "other": "General Query",
}
BASE_SEED: Dict[str, Dict[str, Any]] = {}
SESSIONS: "OrderedDict[str, Dict[str, Dict[str, Any]]]" = OrderedDict()


def _load_customer_index() -> Dict[str, Dict[str, Any]]:
    if not CUSTOMERS_PATH.exists():
        return {}
    data = json.loads(CUSTOMERS_PATH.read_text(encoding="utf-8"))
    return {c["customer_id"]: c for c in data if "customer_id" in c}


def _load_base_seed():
    if BASE_SEED:
        return
    if DEV_THREADS_DIR.exists() and EVAL_OUT_DIR.exists():
        cust_idx = _load_customer_index()
        for out_file in sorted(EVAL_OUT_DIR.glob("*.json"))[:25]:
            t_file = DEV_THREADS_DIR / out_file.name
            if not t_file.exists():
                continue
            try:
                rec = json.loads(out_file.read_text(encoding="utf-8"))
                ticket = rec.get("output")
                thread = json.loads(t_file.read_text(encoding="utf-8"))
                if not ticket:
                    continue
                cid = ticket.get("customer_id")
                cust = cust_idx.get(cid, {})
                phone = (cust.get("phones") or [None])[0] or (thread["messages"][0].get("phone") if thread.get("messages") else None)
                ev = ticket.get("sales_lead", {}).get("evidence", [])
                open_job = next((v.get("open_job") for v in cust.get("vehicles", []) if v.get("open_job")), None)
                ins_exp = (cust.get("vehicles") or [{}])[0].get("insurance_expiry")
                BASE_SEED[thread["thread_id"]] = {
                    "thread": thread,
                    "ticket": ticket,
                    "meta": {
                        "summary": f"{INTENT_LABELS.get(ticket['intent'], 'General Query')} ({ticket['mood']}, {ticket['urgency']} priority)",
                        "key_phrases": ev,
                        "customer_name": cust.get("name"),
                        "customer_phone": phone,
                        "open_job": open_job,
                        "pending_payment_inr": cust.get("pending_payment_inr"),
                        "insurance_expiry": ins_exp,
                        "confidence": 0.9,
                    },
                    "latency_ms": rec.get("latency_ms", 0),
                    "advisor_state": {"resolved": False, "handed_over_to": None, "sales_forwarded": False, "notes": []},
                }
            except Exception:
                continue
    else:
        seed_path = Path(__file__).parent / "seed_data.json"
        if seed_path.exists():
            for it in json.loads(seed_path.read_text(encoding="utf-8")):
                BASE_SEED[it["thread"]["thread_id"]] = it


_load_base_seed()


def _norm_sid(session_id: Optional[str]) -> str:
    return (session_id or "default").strip()[:64] or "default"


def _get_store(session_id: Optional[str], fresh: bool = False) -> Dict[str, Dict[str, Any]]:
    sid = _norm_sid(session_id)
    if sid in SESSIONS and not fresh:
        SESSIONS.move_to_end(sid)
        return SESSIONS[sid]
    store = copy.deepcopy(BASE_SEED)
    SESSIONS[sid] = store
    SESSIONS.move_to_end(sid)
    while len(SESSIONS) > MAX_SESSIONS:  # also applies on reset, so random IDs can't grow memory
        SESSIONS.popitem(last=False)
    return store


def _next_ts(thread: Dict[str, Any]) -> str:
    """Dealer reply time = 1 min after the last message, so the chat stays in order on the thread's own timeline."""
    try:
        last = datetime.fromisoformat(thread["messages"][-1]["ts"])
        return (last + timedelta(minutes=1)).isoformat(timespec="seconds")
    except (KeyError, IndexError, ValueError, TypeError):
        return datetime.now().isoformat(timespec="seconds")


app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/")
async def landing():
    return FileResponse(STATIC_DIR / "index.html", headers={"Cache-Control": "no-store"})


@app.get("/app")
async def cockpit():
    return FileResponse(STATIC_DIR / "app.html", headers={"Cache-Control": "no-store"})


@app.post("/process")
async def process(thread: Dict[str, Any], x_session_id: Optional[str] = Header(None)):
    t0 = time.perf_counter()
    tools = MockToolsClient()
    result = await process_thread(thread, tools)
    latency_ms = round((time.perf_counter() - t0) * 1000)

    store = _get_store(x_session_id)
    tid = thread["thread_id"]
    prev_state = store.get(tid, {}).get("advisor_state") or {
        "resolved": False,
        "handed_over_to": None,
        "sales_forwarded": False,
        "notes": [],
    }
    store[tid] = {
        "thread": thread,
        "ticket": result["ticket"],
        "meta": result["meta"],
        "latency_ms": latency_ms,
        "advisor_state": prev_state,
    }
    return JSONResponse(result["ticket"])


@app.get("/api/tickets")
async def list_tickets(x_session_id: Optional[str] = Header(None)):
    store = _get_store(x_session_id)
    items = list(store.values())
    prio = {"high": 0, "medium": 1, "low": 2}
    items.sort(
        key=lambda x: (
            1 if x.get("advisor_state", {}).get("resolved") else 0,
            0 if x["ticket"]["escalation"]["escalate"] else 1,
            prio.get(x["ticket"]["urgency"], 2),
        )
    )
    return {"items": items}


@app.post("/api/demo/reset")
async def reset_demo_session(x_session_id: Optional[str] = Header(None)):
    """Reset ONLY this browser's isolated session back to clean demo threads."""
    store = _get_store(x_session_id, fresh=True)
    return {"ok": True, "count": len(store)}


@app.get("/api/slots")
async def get_available_slots(date: Optional[str] = None):
    """Fetch real available slots around a requested date from mock-tools."""
    tools = MockToolsClient()
    base = date or "2027-01-14"
    try:
        start_dt = datetime.fromisoformat(base).date()
    except ValueError:
        start_dt = datetime.fromisoformat("2027-01-14").date()

    dates = [(start_dt + timedelta(days=offset)).isoformat() for offset in range(0, 4)]
    try:
        results = await asyncio.gather(*(tools.slot_availability(d_str) for d_str in dates))
    finally:
        await tools.aclose()
    slots: List[Dict[str, Any]] = []
    for res in results:
        if res["ok"] and isinstance(res["data"], list):
            for s in res["data"]:
                if s.get("available"):
                    slots.append(s)
    return {"slots": slots}


@app.post("/api/tickets/{thread_id}/reply")
async def send_reply(thread_id: str, body: Dict[str, Any], x_session_id: Optional[str] = Header(None)):
    """Append advisor WhatsApp/SMS reply to thread and optionally book a chosen slot."""
    store = _get_store(x_session_id)
    item = store.get(thread_id)
    if not item:
        return JSONResponse({"error": "thread_not_found"}, status_code=404)

    message_text = str(body.get("message") or "").strip()
    slot_id = body.get("slot_id")
    slot_date = body.get("date")
    slot_window = body.get("window")

    if slot_id:
        tools = MockToolsClient()
        try:
            res = await tools.create_ticket(
                {
                    "thread_id": f"{thread_id}-advisor-{slot_id}",
                    "customer_id": item["ticket"].get("customer_id"),
                    "intent": item["ticket"].get("intent", "service_booking"),
                    "slot_id": slot_id,
                    "summary": f"Advisor confirmed slot {slot_id}",
                    "escalate": False,
                },
                idempotency_key=f"{x_session_id or 'def'}-{thread_id}-{slot_id}",
            )
        finally:
            await tools.aclose()
        if res["status"] == 409:
            return JSONResponse({"error": "That slot just filled up. Pick another time."}, status_code=409)
        if res["status"] in (400, 404):
            return JSONResponse({"error": "That bay is not open any more. Check free bays again."}, status_code=409)
        if res["status"] not in (200, 201):
            return JSONResponse({"error": "Workshop booking system busy, please retry."}, status_code=503)

        item["ticket"]["booking"]["status"] = "booked"
        item["ticket"]["booking"]["slot_id"] = slot_id
        item["ticket"]["booking"]["ticket_id"] = res["data"].get("ticket_id")
        if slot_date and slot_window:
            item["ticket"]["requested_slot"] = {"date": slot_date, "window": slot_window}
        item["ticket"]["needs_human"] = False

    if message_text:
        item["thread"]["messages"].append(
            {
                "id": f"m_{len(item['thread']['messages']) + 1}",
                "channel": item["thread"]["messages"][-1].get("channel", "whatsapp"),
                "sender": "dealer",
                "phone": item["meta"].get("customer_phone") or "",
                "ts": _next_ts(item["thread"]),
                "type": "text",
                "text": message_text,
            }
        )
    if body.get("mark_resolved"):
        item["advisor_state"]["resolved"] = True
    return {"ok": True, "item": item}


@app.post("/api/tickets/{thread_id}/handover")
async def handover_ticket(thread_id: str, body: Dict[str, Any], x_session_id: Optional[str] = Header(None)):
    store = _get_store(x_session_id)
    item = store.get(thread_id)
    if not item:
        return JSONResponse({"error": "thread_not_found"}, status_code=404)
    target = body.get("target", "Service Manager")
    note = (body.get("note") or "").strip()
    item["advisor_state"]["handed_over_to"] = target
    if note:
        item["advisor_state"]["notes"].append(f"[{target}] {note}")
    if "mark_resolved" in body:
        item["advisor_state"]["resolved"] = bool(body["mark_resolved"])
    return {"ok": True, "item": item}


@app.post("/api/tickets/{thread_id}/forward-sales")
async def forward_sales(thread_id: str, body: Dict[str, Any], x_session_id: Optional[str] = Header(None)):
    store = _get_store(x_session_id)
    item = store.get(thread_id)
    if not item:
        return JSONResponse({"error": "thread_not_found"}, status_code=404)
    note = (body.get("note") or "").strip()
    item["advisor_state"]["sales_forwarded"] = True
    if note:
        item["advisor_state"]["notes"].append(f"[Sales Team] {note}")
    return {"ok": True, "item": item}


@app.post("/api/demo/seed")
async def seed_demo(x_session_id: Optional[str] = Header(None)):
    """Process 4 diverse dev threads live through POST /process logic for this session."""
    if not DEV_THREADS_DIR.exists():
        return {"ok": False, "reason": "dev threads folder not mounted"}
    sample_names = ["D001.json", "D002.json", "D004.json", "D006.json"]
    store = _get_store(x_session_id)
    tools = MockToolsClient()
    processed: List[str] = []
    try:
        for name in sample_names:
            f = DEV_THREADS_DIR / name
            if not f.exists():
                continue
            thread = json.loads(f.read_text(encoding="utf-8"))
            t0 = time.perf_counter()
            result = await process_thread(thread, tools)
            tid = thread["thread_id"]
            store[tid] = {
                "thread": thread,
                "ticket": result["ticket"],
                "meta": result["meta"],
                "latency_ms": round((time.perf_counter() - t0) * 1000),
                "advisor_state": {"resolved": False, "handed_over_to": None, "sales_forwarded": False, "notes": []},
            }
            processed.append(tid)
    finally:
        await tools.aclose()
    return {"ok": True, "processed": processed}
