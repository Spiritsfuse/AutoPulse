"""End-to-end workflow & edge-case tests for AutoPulse APIs and Cockpit UI."""
import re
import sys
from pathlib import Path
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "agent"))

import main  # noqa: E402

client = TestClient(main.app)


def test_landing_and_cockpit_no_store_and_js_integrity():
    r1 = client.get("/")
    r2 = client.get("/app")
    assert r1.status_code == 200 and r1.headers.get("cache-control") == "no-store"
    assert r2.status_code == 200 and r2.headers.get("cache-control") == "no-store"

    # Verify every function called in app.html inline handlers or templates is defined
    html = r2.text
    required_fns = [
        "cleanWord", "fmtDate", "fmtDateTime", "showToast", "getCategory",
        "badgeFor", "highlightText", "filteredItems", "loadTickets", "clearDetailPanes",
        "renderTabs", "setCat", "resetFilters", "renderQueue", "selectById",
        "saveDrafts", "fetchSlotsFor", "pickSlot", "renderDetails", "copyPhone",
        "sendReply", "doHandover", "forwardSales", "openModal", "closeModal",
        "fillPreset", "runLiveSim",
    ]
    for fn in required_fns:
        assert re.search(rf"function\s+{fn}\s*\(", html), f"Missing JS function: {fn}"


def test_advisor_workflows_reply_slot_409_handover_sales():
    r = client.get("/api/tickets")
    assert r.status_code == 200
    items = r.json()["items"]
    assert len(items) >= 5

    # Pick Manoj Patel (D021, has open_job) and Naveen Singh (D005, waiting_customer)
    tid_open_job = next(x["ticket"]["thread_id"] for x in items if x["meta"].get("open_job"))
    tid_waiting = next(x["ticket"]["thread_id"] for x in items if x["ticket"]["booking"]["status"] == "awaiting_customer")

    # 1. Save follow-up note WITHOUT resolving
    ho1 = client.post(f"/api/tickets/{tid_open_job}/handover", json={"target": "Service Manager", "note": "Ringing, retry 4 PM", "mark_resolved": False})
    assert ho1.status_code == 200
    assert ho1.json()["item"]["advisor_state"]["resolved"] is False
    assert "[Service Manager] Ringing, retry 4 PM" in ho1.json()["item"]["advisor_state"]["notes"]

    # 2. Mark Done resolves it
    ho2 = client.post(f"/api/tickets/{tid_open_job}/handover", json={"target": "Service Manager", "note": "Spoke and resolved", "mark_resolved": True})
    assert ho2.status_code == 200
    assert ho2.json()["item"]["advisor_state"]["resolved"] is True

    # 3. Text-only WhatsApp reply keeps ticket open and appends dealer bubble
    msg_count_before = len(next(x for x in client.get("/api/tickets").json()["items"] if x["ticket"]["thread_id"] == tid_waiting)["thread"]["messages"])
    rep1 = client.post(f"/api/tickets/{tid_waiting}/reply", json={"message": "Sir morning ya afternoon?"})
    assert rep1.status_code == 200
    assert len(rep1.json()["item"]["thread"]["messages"]) == msg_count_before + 1
    assert rep1.json()["item"]["ticket"]["booking"]["status"] == "awaiting_customer"

    # 4. Slot booking via reply handles 409 slot_full cleanly
    with patch("main.MockToolsClient.create_ticket", new=AsyncMock(return_value={"status": 409, "data": {"error": "slot_full"}})):
        rep_full = client.post(f"/api/tickets/{tid_waiting}/reply", json={"message": "Booked!", "slot_id": "S0118M", "date": "2027-01-18", "window": "morning"})
    assert rep_full.status_code == 409

    # 5. Slot booking succeeds on 201
    with patch("main.MockToolsClient.create_ticket", new=AsyncMock(return_value={"status": 201, "data": {"ticket_id": "T88888"}})):
        rep_ok = client.post(f"/api/tickets/{tid_waiting}/reply", json={"message": "Confirmed!", "slot_id": "S0118M", "date": "2027-01-18", "window": "morning"})
    assert rep_ok.status_code == 200
    assert rep_ok.json()["item"]["ticket"]["booking"]["status"] == "booked"
    assert rep_ok.json()["item"]["ticket"]["booking"]["slot_id"] == "S0118M"

    # 6. Forward sales lead
    fs = client.post(f"/api/tickets/{tid_waiting}/forward-sales", json={"note": "Interested in Fronx exchange"})
    assert fs.status_code == 200
    assert fs.json()["item"]["advisor_state"]["sales_forwarded"] is True


def test_session_isolation_reopen_and_reset_demo():
    h_a = {"X-Session-Id": "session_alpha"}
    h_b = {"X-Session-Id": "session_beta"}

    items_a = client.get("/api/tickets", headers=h_a).json()["items"]
    tid = items_a[0]["ticket"]["thread_id"]

    # Session A marks ticket Done
    r_done = client.post(f"/api/tickets/{tid}/handover", json={"target": "Advisor Resolved", "note": "Closed in A", "mark_resolved": True}, headers=h_a)
    assert r_done.json()["item"]["advisor_state"]["resolved"] is True

    # Session B must still see that ticket as open (isolated!)
    items_b = client.get("/api/tickets", headers=h_b).json()["items"]
    b_item = next(x for x in items_b if x["ticket"]["thread_id"] == tid)
    assert b_item["advisor_state"]["resolved"] is False

    # Session A reopens ticket
    r_reopen = client.post(f"/api/tickets/{tid}/handover", json={"target": "Advisor Resolved", "note": "Reopened", "mark_resolved": False}, headers=h_a)
    assert r_reopen.json()["item"]["advisor_state"]["resolved"] is False

    # Session A resets demo cleanly
    client.post(f"/api/tickets/{tid}/handover", json={"target": "Advisor Resolved", "note": "Done again", "mark_resolved": True}, headers=h_a)
    r_rst = client.post("/api/demo/reset", headers=h_a)
    assert r_rst.status_code == 200 and r_rst.json()["ok"] is True
    items_a_after = client.get("/api/tickets", headers=h_a).json()["items"]
    a_item = next(x for x in items_a_after if x["ticket"]["thread_id"] == tid)
    assert a_item["advisor_state"]["resolved"] is False
    assert a_item["advisor_state"]["notes"] == []
