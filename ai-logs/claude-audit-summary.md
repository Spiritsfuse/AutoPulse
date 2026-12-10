# Final Audit Summary (Service Advisor + adversarial QA pass)

Scope: agent/main.py, agent/pipeline.py, agent/static/app.html, agent/static/index.html. Architecture and .env untouched.

## Bugs fixed
1. main.py: `/api/demo/reset` skipped the session LRU cap, so random X-Session-Ids grew memory without limit. Now shares `_get_store(fresh=True)`.
2. main.py: dealer replies used the real clock (2026), landing after 2027 customer messages. Now 1 min after the last message.
3. main.py: unknown/closed slot returned a misleading "busy, retry" (503). Now a friendly 409; non-string `message` no longer 500s.
4. main.py: seed "Why" text showed raw "Payment Query (neutral, medium priority)". Uses plain intent labels.
5. pipeline.py: a requested date before `thread.now` could be auto-booked; now `awaiting_customer`. Unconfirmed ticket (tools kept failing) now sets `needs_human`.
6. app.html: customer text/notes/evidence were unescaped (HTML injection); now escaped.
7. app.html: Refresh wiped typed reply; picking a slot overwrote typed text; stale "confirmed" draft survived tab switch without a booking; bay date reset after Check Free Bays; empty/past dates hit the API.
8. app.html: raw "Mood: angry / Urgency: high" shown; now "Angry / High".
9. app.html: reset in another tab showed raw `thread_not_found`; now friendly + auto-refresh. A 409 slot conflict now clears stale slots. Reset Demo also clears search.
10. index.html -> app.html: "Open this ticket" opened an arbitrary first chat; now deep-links via `?ticket=`.
11. app.html (<980px): tapping a chat showed nothing visible; now scrolls to the chat pane.

## Verification
`python -m pytest tests/ -v` -> 13 passed (6 existing + 7 new regressions). Both inline scripts pass `node --check`.
Not verified in a real browser; mobile and deep-link behavior is code-reviewed only.
