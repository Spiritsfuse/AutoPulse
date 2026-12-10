# AutoPulse: AI Service Desk Agent for Indian Dealerships

> Hinglish, Hindi & English WhatsApp/SMS Service Desk Agent with idempotent slot booking, prompt-injection defense, hidden sales lead detection, and a Tier-2/Tier-3 Service Advisor Cockpit.

---

## Live Architecture

```
WhatsApp / SMS Thread (POST /process)
  │
  ▼  1. Deterministic Pre-Filter (0 LLM calls)
  │     • Extracts phones & Indian registration numbers (e.g. KA05MH1234)
  │     • Regex prompt-injection detection + resilient customer_lookup
  │
  ▼  2. Single-Call Structured LLM Extraction (Gemini Free Tier / Groq / OpenRouter)
  │     • Resolves relative dates ("kal", "parso", "next Saturday") vs thread.now
  │     • Outputs strict schema/ticket.schema.json fields + verbatim lead quotes
  │
  ▼  3. Deterministic Guardrails & Resilient Tool Executor
  │     • Exponential backoff + jitter on HTTP 503s (mock-tools) & 429s (LLM)
  │     • Mandatory Idempotency-Key: <thread_id> on POST /create_ticket (0 duplicates)
  │     • Never books an unrequested slot (409 / full / unclear → awaiting_customer)
  │     • Escalation priority: legal_threat > safety_risk > angry; abstains if unsure
```

---

## Key Features
- **Hinglish / Hindi / English Multi-Day Threads:** Tracks cross-channel (WhatsApp + SMS) updates like *"Tuesday nahi, Thursday kar do"*.
- **Idempotent & Fault-Tolerant:** Survives 15% injected HTTP `503` failures and `failed_after_commit` errors via persistent `httpx` connection pooling + `Idempotency-Key` retries (`0` duplicate tickets).
- **Token & Call Budget:** Averages **1.0 LLM call** and **1,628 tokens/thread** (well inside the `<= 3` calls / `<= 4,000` tokens target).
- **Tier-2/Tier-3 Advisor Cockpit (`/app`):** Categorized queues (**Urgent Calls**, **Waiting Reply**, **Booked**, **New Car Buyers**, **Done**), **per-browser session isolation (`X-Session-Id`) + 1-click `Reset Demo`**, **Workshop Job Card & Pending Bill** context (`open_job`, `pending_payment_inr`, `insurance_expiry`), Indian date formatting (`17 Jan (Sun)`), plain non-technical wording, live workshop bay picker, always-available WhatsApp reply box, follow-up notes (`Save Note Only` vs `Mark Done`, plus `Reopen Chat` inside `Done`), `Copy` phone action, keyboard navigation (`↑`/`↓`), and a `[TEST]` live WhatsApp simulator. New: **English / à¤¹à¤¿à¤à¤¦à¥ / Hinglish switcher** (whole app + ready replies), **light and dark mode**, a **Behind the scenes** tab, shared assets under `/static`, Trackaroo green theme, a redesigned landing page with a live WhatsApp-style demo, and a **guided tour** (`Take a tour` button, or `/app?tour=1`) that spotlights each area of the desk and says what it does; it auto-runs once for first-time visitors. Safety details: typed replies survive Refresh/slot picks, past dates are blocked in the bay picker (Sundays are closed), customer text is HTML-escaped, the landing page's *Open this ticket* link jumps straight to the new ticket, and tapping a chat on a narrow screen scrolls to it.
- **Interactive Product Landing Page (`/`):** Clean light-and-navy dealership SaaS theme with a live Hinglish AI tester, preset examples, 3-step progress indicator, and a **How It Works** (`#how`) comparison section.

## Live Demo & Measured Benchmark (60 Dev Threads)
- **Live Agent & Cockpit:** `https://autopulse-agent.onrender.com/` & `https://autopulse-agent.onrender.com/app`
- **Measured `results.json`:** `intent_f1: 0.881` | `field_accuracy: 0.949` | `escalation_recall: 1.00` | `lead_recall: 1.00` | `lead_precision: 1.00` | `injection_detection: 1.00` | `duplicate_tickets: 0` | `avg_llm_calls: 1.0` | `avg_tokens: 1,628`

---

## Quick Start (`docker compose`)

1. Create `.env` in the repo root (do not commit):
   ```env
   LLM_PROVIDER=gemini
   LLM_MODEL=gemini-2.5-flash
   LLM_API_KEY=your_free_api_key
   ```
2. Start both `mock-tools` (`:8081`) and `agent` (`:8000`):
   ```bash
   docker compose up --build
   ```
3. Open:
   - **Landing Page:** `http://localhost:8000/`
   - **Service Advisor Cockpit:** `http://localhost:8000/app` (click **Load 5 Sample Chats**)

---

## Running Evaluation

```bash
pip install -r eval/requirements.txt
python eval/run_dev.py --agent http://localhost:8000/process --tools http://localhost:8081 \
  --threads dev/labelled/threads --out eval/outputs
python eval/score.py --outputs eval/outputs --labels dev/labelled/labels --tools http://localhost:8081 --json
```

See [DECISIONS.md](DECISIONS.md) for model choices, 429/503 handling, and known failure modes, and [results.json](results.json) for benchmark metrics.

---

## Screenshots

### Product Landing Page (`/`)
![AutoPulse Landing Page](docs/screenshots/landing.png)

### Tier-2/Tier-3 Service Advisor Cockpit (`/app`)
![AutoPulse Advisor Cockpit](docs/screenshots/cockpit.png)
