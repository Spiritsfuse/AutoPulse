---
name: ui-ux-craft
description: Use when designing, reviewing, or improving AutoPulse's landing page (/) and Tier-2/Tier-3 dealership Service Advisor Cockpit (/app) for visual polish, Indian date/Hinglish readability, and non-technical UX.
---

# AutoPulse UI/UX Craft Rules
1. **Zero Technical Jargon in `/app`:** Never expose `thread_id`, `customer_id`, `Avg AI Calls`, `ms`, `injection_detected`, or raw enums (`noise_vibration`). Use plain dealership language (*"Urgent Calls"*, *"Discount Trick Ignored"*, *"Unusual Noise / Vibration"*).
2. **Indian Date & Time Clarity:** Format all dates as `17 Jan (Sun)` or `14 Jan, 11:00 AM` — never raw `YYYY-MM-DD` or `MM-DD`.
3. **Preserve User Input & Always Allow Replies:** Never wipe typed WhatsApp messages or notes on slot selection; allow advisors to reply even on `Booked` or `Urgent` threads.
4. **Separate Follow-Up vs. Close:** Allow saving a follow-up note without forcing ticket closure; provide 1-click Copy Phone alongside `tel:`.
5. **Latency Transparency:** Show live step-by-step progress when analyzing threads so 5–10s AI + flaky-tool latency never feels frozen.
6. **Landing Page Flow:** Every anchor CTA (`#how`) must scroll smoothly into a rich, distinct below-the-fold section.
