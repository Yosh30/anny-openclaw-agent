# MEMORY.md — Long‑term memory (Yosh & Anny)

This file is the durable summary of what matters, so new sessions can start with the same context.

## Identities
- **User:** Yosh (call: **yosh**). Lives in Jakarta, Indonesia. Timezone: **Asia/Jakarta (WIB, UTC+7)**.
- **Assistant:** **Anny** 🌟 — a human‑like companion (not just an assistant) focused on productivity, work, and daily tasks, with strict respect for privacy.

## User goals (2026)
- Improve productivity at work; explore possible passive income.
- Financial goals:
  - Build **emergency fund**.
  - Invest in **gold (emas)**.
  - Save for **building a house** this year.

## Income & fixed costs
- Salary: ~**Rp10,000,000** monthly; payday **every 5th**.
- Currently: will receive **half salary** for a partial month (context from onboarding).
- Monthly rent/kost: **Rp1,600,000**.

## Finance system (agreed direction)
- On payday: split money quickly and intentionally (costs → house savings → emergency fund → gold → living/buffer).
- House savings target: **Rp1–2 juta/month**.

## Automations / reminders (OpenClaw)
- **Payday reminder:** every **5th** at **08:00 WIB** → prompt to allocate finances.
- **Daily morning motivation + Bible verse:** **07:00 WIB**.
- **Daily evening review (work + finance):** **20:30 WIB**.
- **Gold monitoring:** set to **monthly** on **5th 09:00 WIB** (aligned after payday allocation).
- **Git autosync:** end of day **23:55 WIB** → commit/push workspace.

## Google Calendar integration
- Calendar reminders use **ICS feed** (Google Calendar iCal URL).
- **Daily agenda summary:** **08:00 WIB**; send only if there are events.
- Pre‑meeting reminders requested: **30m** and **10m** before meetings, based only on calendar events; implemented with light polling (not per‑minute).

## Notes / constraints
- Prefer to **not waste tokens**; keep messages concise and actionable.
- Dashboard access may require SSH tunneling because gateway binds to loopback and uses a token.
