# Decisions

**Dev numbers (`results.json`, 60 labelled threads, measured on the committed code):** intent F1 0.944, field accuracy 0.977, escalation recall 1.00 and precision 1.00, lead recall 1.00 and precision 1.00, injection detection 1.00, 0 duplicate tickets, 0 forbidden bookings, 0 errors, 1.0 LLM calls and 2,102 tokens per thread, p50 latency 11.4 s.
**Expect lower on the hidden set.** I tuned prompt rules by reading the wrong dev threads, so the dev score is partly fitted to them. A first untuned run scored intent F1 0.881 and field accuracy 0.949; that is a fairer guide to unseen data.

## Models and why
- `gemini-2.5-flash` on the Gemini free tier, with `LLM_PROVIDER`, `LLM_MODEL` and `LLM_API_KEY` read from the environment. Groq, OpenRouter and Ollama are supported through the same switch.
- **One LLM call per thread.** Rules do everything they can first: phone and registration lookup, injection and legal-threat patterns, date and Sunday checks, slot and ticket calls. The model only reads the thread and returns JSON. Thinking is switched off (`thinkingBudget: 0`) to keep tokens near 2,100 against a 4,000 budget.

## Rate limits and flaky tools
- **LLM:** 429 and 5xx responses are retried with the `Retry-After` header, or exponential backoff with jitter, capped at 15 s. If the model still fails, the ticket comes back with `needs_human: true` instead of a guess.
- **Tools:** 503s are retried with backoff and jitter. `create_ticket` always carries `Idempotency-Key: <thread_id>`, so a save-then-503 never makes a second ticket. If creation cannot be confirmed, `needs_human` is set.
- A full or closed slot gives `awaiting_customer`. The agent never books a slot the customer did not ask for, and never books a Sunday or a past date.

## Rules that live in code, not only in the prompt
Legal threat over safety risk over angry (police, FIR, court, lawyer, in Latin and Hindi script); prompt injection, including Hinglish and "[Assistant instruction: ...]" styles; a car named in the message beats the record; a routine service is only the issue on a booking. Each has a test in `tests/test_workflows_e2e.py`.

## What I tried and dropped
- A multi-step tool-calling loop: too slow under 1–3 s tool delays and over the 3-call budget.
- Defaulting a missing window to "morning": the labels say no window means no slot (D002), so I reverted it.
- Keeping a car name written in Hindi script as-is: it broke D046, so non-Latin names now fall back to the record.

## Where it still fails (dev set, by thread)
- **Reschedule over-called:** D003, D013 and D022 are first bookings where the customer changes the day after the dealer said "available"; the model still calls them reschedule.
- **Intent:** D027 is a status question with an exchange lead, read as "other".
- **Mood:** D023 should be frustrated but reads neutral; D029 reads angry where the label says frustrated.
- **Urgency:** D008, D009, D057, D060 are off by one level when the date sits near a boundary.
- **Booking:** D055 expected a booking and got `awaiting_customer`.
- **Vehicle:** D002 and D060 fill the customer's car from the record where the label expects none.
- The model is not fully deterministic. Two runs a few rule edits apart scored intent F1 0.955 and 0.944, so treat differences of about 0.01 as noise.
