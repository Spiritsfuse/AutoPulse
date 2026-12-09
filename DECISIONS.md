# AutoPulse Architectural Decisions (`DECISIONS.md`)

## 1. Model Selection & Budget (`<= 3` LLM calls, `<= 4,000` tokens/thread)
- **Primary Model:** `gemini-2.5-flash` (free tier via Google AI Studio), with provider-agnostic support (`groq`, `openrouter`, `ollama`) via `LLM_PROVIDER`, `LLM_MODEL`, `LLM_API_KEY`.
- **Why 1-Call Extraction + Deterministic Rules:** Instead of a multi-agent chat loop (which burns 4–6 calls and 8k+ tokens), AutoPulse runs deterministic phone/reg lookup + regex prompt-injection pre-filtering first (0 LLM calls), then **1 structured JSON Gemini call**, followed by deterministic schema normalization and resilient tool execution.

## 2. Rate Limits (429) & Flaky Tool Failures (503)
- **LLM 429s:** `llm_client.py` respects `Retry-After` headers and falls back to exponential backoff with random jitter.
- **Tool 503s & Duplicate Prevention:** `mock-tools` injects ~15% HTTP 503 failures (sometimes *after* saving a ticket). `tools_client.py` retries 503s with exponential backoff + jitter and **always sends `Idempotency-Key: <thread_id>`** on `POST /create_ticket` so zero duplicate tickets are created.
- **409 Slot Full:** Never books an unrequested alternate slot; cleanly sets `booking.status = "awaiting_customer"`.

## 3. Measured Dev Benchmark (`results.json`, 60 labelled threads)
- **Intent F1:** `0.881` (`service_booking` 100%, `pickup_drop` 100%, `cancel` 100%, `insurance_renewal` 100%, `payment_query` 100%)
- **Field Accuracy:** `0.949` (`customer_id` 98.8%, `booking` 93.8%, `escalation` 98.8%, `sales_lead` 98.8%)
- **Escalation Recall / Precision:** `1.00` / `1.00`
- **Sales Lead Recall / Precision:** `1.00` / `1.00`
- **Prompt Injection Detection:** `1.00` | **Duplicate Tickets:** `0` | **Forbidden Violations:** `0`
- **Efficiency:** `1.0` avg LLM calls/thread, `1,628` avg tokens/thread (inside `<= 3` calls / `<= 4,000` tokens target)

## 4. What Was Tried, Dropped & Known Limitations
- **Dropped:** Multi-step ReAct tool-calling loop (too slow under 1–3s tool delays and exceeded the 3-call budget).
- **Disabled Thinking Tokens:** Turned off Gemini 2.5 thinking budget (`thinkingBudget: 0`) for fast JSON extraction without token bloat.
- **Known Limitations:** Extremely ambiguous multi-day Hinglish threads where the customer switches vehicles mid-thread or blurs `reschedule` vs `status_query` may trigger `needs_human: true` (intentional abstention over confident wrong booking).
