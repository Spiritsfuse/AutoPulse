# Claude Code session: how I directed the work, and what it measured

The prompts below are **refined for clarity and brevity; they are not a verbatim export.** Each keeps the instruction I gave and the reason. The last section is a separate list of prompts I would have given, and it is marked as such.

## What this process produced (all checkable in the repo)

**Evaluation drove the accuracy work.** I ran the 60 labelled threads, read every wrong one, and fixed patterns instead of single cases.

| | First run | Final run (`results.json`) |
|---|---|---|
| Intent F1 | 0.881 | 0.944 |
| Field accuracy | 0.949 | 0.977 |
| Escalation recall / precision | 1.00 / 1.00 | 1.00 / 1.00 |
| Duplicate tickets, forbidden bookings, errors | 0, 0, 0 | 0, 0, 0 |
| LLM calls and tokens per thread | 1.0 and 1,628 | 1.0 and 2,102 |

What the per-thread diff found, and what I changed:
- Reschedules read as new bookings, and complaints read as pickups: rewrote the intent rules from the label notes.
- A police or FIR threat tagged only "angry": added a rule-based legal-threat check behind the prompt. It matches all 3 labelled legal threats with 0 false positives.
- Injection regex caught 1 of 6 labelled injections: added Hinglish and "[Assistant instruction: ...]" patterns, now 5 of 6 on the regex alone, with 0 false positives. The model covers the rest.
- A car named in the message was overwritten by the customer's record: fixed, then the run caught my own regression on a Hindi-script car name (D046), fixed with a test.
- A rule I added ("default the window to morning") was contradicted by the labels (D002). I reverted it.
- Remaining misses are named by thread id in `DECISIONS.md`, and I state there that the dev score is partly fitted.

**Tests: 38 pass** (`python -m pytest tests mock-tools/tests`): 19 agent and workflow tests and 19 for the mock tools. They cover, among others:
- idempotent replay and the "saved, then failed" case on the mock tools, with the evaluation as the agent-side proof: 0 duplicate tickets over 60 threads at a 15% failure rate;
- a past date is never booked, and an unconfirmed ticket sets `needs_human`;
- one browser's session never shows another's tickets, and Reset Demo keeps the session store bounded;
- blank, missing and very long session ids do not crash;
- a slot that is unknown, closed or full gives a friendly conflict, not an error;
- customer text is HTML-escaped in both pages;
- no developer wording leaks into either page;
- the legal-threat, injection-style, car-handling and Hindi-script cases above.

**Backend engineering**
- One LLM call per thread; rules do lookup, dates, Sundays, injection, legal threat and booking checks first.
- `Idempotency-Key` on every ticket, retries with backoff and jitter for 503s and 429s, `Retry-After` honoured, and abstention (`needs_human`) when a call or a ticket cannot be confirmed.
- Per-browser sessions with a bounded store, and a reset that respects the bound.

**Frontend robustness**
- Plain words only, checked by a test; English, Hindi and Hinglish across both pages, including the ready replies.
- Light and dark mode, saved per browser, applied before first paint; reduced-motion respected.
- Mobile layout checked in headless-browser screenshots (down to about 500px), a guided tour that says what each area does, and a deep link from the landing demo to the new ticket.
- Typed replies survive refresh and slot picks, past dates are blocked in the bay picker, and customer text is escaped.

## The prompts that shaped the product

1. **Audit as the user and as a tester.** "Read `CLAUDE.md`, `BRIEF.md`, the skills, `agent/`, `tests/` and the masterguide. Keep edits surgical: no architecture rewrite, never touch `.env`. Act as a Tier-2/3 service advisor and an adversarial tester. Audit both pages, `main.py` and `pipeline.py`: bay-picker edge cases, two browsers on one desk, screens under 980px, any developer wording. Fix only real bugs, add a regression test for each, run `python -m pytest tests/ -v`."
2. **Keep the words plain.** "A screen showed 'AI: 1.0 call · 14.5s'. This is for dealership staff in Tier-2/3 cities. No developer terms anywhere."
3. **Check it on a phone yourself.** "Open the pages in a browser and make sure they work on mobile. You may change any UI or UX you need to."
4. **Make it Trackaroo.** "Move to the Trackaroo green. Make the landing page and the demo beautiful. Add onboarding that highlights each section and says what it does."
5. **Ship it with only my name.** "Push to `Spiritsfuse/AutoPulse`. The author on every commit is only me, with no Claude attribution."
6. **Make it a product too.** "It should stand alone as an AI agent product as well as this take-home. Add interactive animations, English, Hindi and Hinglish with a switcher, and light and dark mode in the Trackaroo dark green. Re-audit the UI and UX and make it clearly better."
7. **Ask why, then fix the cause.** "Feedback says a police or FIR threat was tagged only 'angry'. Why did your audit not find it? Fix it and anything similar, and improve the prompts if needed."
8. **Make the numbers honest.** "`results.json` must come from the committed code. `DECISIONS.md` must name the models, the rate-limit handling, what was dropped and the threads that still fail. Put the logs in `ai-logs/`. Include everything the starter-kit README asks for."
9. **Work the way I would.** "Run the full evaluation only after a final change. Commit and push each fix as soon as it is done and tested, without waiting to be asked."

## Prompts I would have given

These are the short prompts I would use today, in this order. They are not part of the session above.

1. "Read the brief and list the scoring table. Plan by points, accuracy and honest numbers first. No code yet."
2. "Run the 60 labelled threads. Show every wrong thread grouped by pattern. Save the score to `results.json` with the date."
3. "Fix the biggest pattern: in the prompt if it is judgment, in code if it is a hard rule. Re-run, and keep a change only if the score improves and I can explain why."
4. "Break it on purpose: 503s after a save, 429s, duplicate sends, injection in Hinglish and Hindi. Add a test for each."
5. "Every hard rule in the brief must be enforced in code and tested: legal over safety over angry, no unrequested slot, Sundays closed, abstain when unsure."
6. "Build `/app` for a Tier-2/3 advisor on a phone: plain words, colour-coded urgency, one line saying why, one-tap done or handover, a ready reply, a bay picker."
7. "Add English, Hindi and Hinglish, light and dark mode and a guided tour. Build `/` for dealership owners with a live demo and numbers copied from `results.json`."
8. "Test both pages at 390px in all three languages and both themes. List every problem and fix it before saying it works."
9. "Rewrite `results.json` from a fresh run on committed code. Keep `DECISIONS.md` to one page with the failing thread ids."
10. "Commit small and often from the first hour. Export the AI session before the deadline."
