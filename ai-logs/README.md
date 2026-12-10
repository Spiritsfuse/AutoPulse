# AI logs

How the AI was directed on AutoPulse. Everything here was exported from real Claude Code sessions.

| File | What it is |
|---|---|
| `session-claude-code.md` | The Claude Code session: every prompt I wrote, the assistant's replies, and one line for each action it took. System text, tool output and file contents are left out, and keys or emails are replaced with `[redacted]`. |
| `claude-audit-summary.md` | The AI's own summary of one audit pass. It is a summary, not evidence of direction; read the session file for that. |

## Where I steered the AI (from the session)

- **Set the rules before any code:** read the brief and the starter kit first, keep edits surgical, never rewrite the architecture, never touch `.env`, and write a regression test for every real bug.
- **Made the AI test like a user:** act as a Tier-2/3 service advisor and as an adversarial tester, covering bay-picker edge cases, two browsers on one desk, and phone-sized screens.
- **Kept the product plain:** rejected wording like "AI: 1.0 call" because dealership staff should never see developer terms.
- **Demanded real checks, not claims:** the AI had to open the pages itself and confirm they work on mobile.
- **Shaped the product direction:** asked for the Trackaroo green theme, a guided tour that says what each section does, English / Hindi / Hinglish switching, and light and dark mode, so it works as a standalone product as well as this take-home.
- **Protected authorship:** insisted that commits carry only my name, and checked the remote and the author after each push.
- **Pushed on quality:** when a bug turned out to be missed (a police/FIR threat tagged only "angry"), I asked why the audit had not found it. That led to a per-thread diff against the labels and a rule-based check behind the prompt.
- **Asked for ownership:** told the AI to run evaluations, commit and push by itself instead of waiting to be told.

## What the AI got wrong, and how it was caught

- It audited the UI and plumbing first and did not run the labelled evaluation. Asking "why wasn't this found?" led to the per-thread diff and then to targeted prompt rules.
- Its first car-handling fix broke a Hindi-script case (D046). The labelled run caught it and it was fixed with a test.
- It first added a prompt rule ("default the window to morning") that the labels contradict (D002). It was reverted after checking the label notes.

## What I would do differently

1. **Start from the scoring table.** Accuracy, robustness and honest numbers are 60 of 100 points; the two UI rows are 25. I should have pointed the AI at the evaluation first and the screens second.
2. **Run the labelled set on day one** and read every wrong thread. Most of the gains came from reading label notes, for example that a confirmed booking moved in the same thread is a reschedule.
3. **Re-run after every change to the agent** and rewrite `results.json` each time, so the numbers always describe the code that is committed.
4. **Commit small and often from the first hour,** so the history shows the agent being built instead of arriving in one commit.
5. **Export the AI session as I go,** not at the end.
6. **Never leave a rule only in the prompt.** If the brief gives a hard rule (legal threat over safety risk over angry), add a plain code check behind it.
7. **Keep `DECISIONS.md` specific:** real per-intent numbers, named threads that still fail, and what I tried and dropped.
8. **Do UI polish last,** once the accuracy numbers are measured and honest.
