---
name: eval-and-audit
description: Use when running the AutoPulse Service Desk Agent evaluation against dev/labelled, diagnosing misclassified threads, or updating results.json and DECISIONS.md.
---

# Eval & Audit Workflow
1. Ensure `mock-tools` is running (`docker compose up -d mock-tools`) and reset state (`POST http://localhost:8081/admin/reset`).
2. Run `eval/run_dev.py` and `eval/score.py --json` to get `intent_f1`, `field_accuracy`, `escalation_recall`, `avg_llm_calls`, `avg_tokens`.
3. Inspect the top 5 failing threads in `eval/outputs` vs `dev/labelled/labels` and fix systemic rules/prompts without hardcoding thread IDs.
4. Write honest metrics to `results.json` in the repo root.
