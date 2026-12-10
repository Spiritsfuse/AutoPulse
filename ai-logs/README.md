# AI logs

How the AI was directed on AutoPulse. Everything here was exported from real Claude Code sessions.

| File | What it is |
|---|---|
| `session-claude-code.md` | The Claude Code session: every prompt I wrote, the assistant's replies, and one line for each action it took. System text, tool output and file contents are left out, and keys or emails are replaced with `[redacted]`. |
| `claude-audit-summary.md` | The AI's own summary of one audit pass. It is a summary, not evidence of direction; read the session file for that. |

## Where I steered the AI (from the session)

- Rejected the first UI because it showed developer wording ("AI: 1.0 call"). The users are Tier-2/3 dealership staff.
- Required real mobile checks instead of "should be responsive".
- Compared the app against a competitor's design and asked for a better one: three languages, light and dark mode, a guided tour.
- Caught that the first push went to the wrong remote and demanded only my name as the author.
- Pushed back on work that was only "done" in the AI's own words, and asked for measured numbers in `results.json` instead.
- Used a reviewer's scoring of another submission as a checklist for my own repo. That found a stale `results.json`, a generic `DECISIONS.md`, and a real bug: a police/FIR threat tagged only "angry".

## What the AI got wrong, and how it was caught

- It audited the UI and plumbing but never ran the labelled evaluation. I asked why a legal-threat bug was missed; the fix was a rule-based check plus a per-thread diff against the labels.
- Its first car-handling fix broke a Hindi-script case (D046). The labelled evaluation caught it and it was fixed with a test.
- It first tuned a prompt rule ("default the window to morning") that the labels contradict (D002). It was reverted after checking the label notes.
