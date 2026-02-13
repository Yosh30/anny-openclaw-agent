#!/usr/bin/env python3
import argparse
import datetime as dt
import json
import re
import sys
import urllib.request
from zoneinfo import ZoneInfo
from pathlib import Path

TZ = ZoneInfo("Asia/Jakarta")
STATE_PATH = Path("/home/anugra99/.openclaw/workspace/.ics-reminder-state.json")


def unfold_ics(text: str):
    lines = text.splitlines()
    out = []
    for line in lines:
        if line.startswith((" ", "\t")) and out:
            out[-1] += line[1:]
        else:
            out.append(line)
    return out


def parse_dt(value: str):
    value = value.strip()
    if re.fullmatch(r"\d{8}", value):
        d = dt.datetime.strptime(value, "%Y%m%d").replace(tzinfo=TZ)
        return d, True
    if value.endswith("Z"):
        d = dt.datetime.strptime(value, "%Y%m%dT%H%M%SZ").replace(tzinfo=dt.timezone.utc).astimezone(TZ)
        return d, False
    if re.fullmatch(r"\d{8}T\d{6}", value):
        d = dt.datetime.strptime(value, "%Y%m%dT%H%M%S").replace(tzinfo=TZ)
        return d, False
    return None, False


def parse_events(ics_text: str):
    lines = unfold_ics(ics_text)
    events, cur = [], None
    for line in lines:
        if line == "BEGIN:VEVENT":
            cur = {}
        elif line == "END:VEVENT" and cur is not None:
            events.append(cur)
            cur = None
        elif cur is not None and ":" in line:
            k, v = line.split(":", 1)
            key = k.split(";", 1)[0]
            cur[key] = v
    parsed = []
    for e in events:
        start_raw = e.get("DTSTART")
        if not start_raw:
            continue
        start_dt, all_day = parse_dt(start_raw)
        if not start_dt:
            continue
        parsed.append({
            "uid": e.get("UID", ""),
            "summary": e.get("SUMMARY", "(Tanpa judul)"),
            "description": e.get("DESCRIPTION", "-").replace("\\n", " ").strip() or "-",
            "location": e.get("LOCATION", "-").strip() or "-",
            "url": e.get("URL", "").strip(),
            "start": start_dt,
            "all_day": all_day,
        })
    return sorted(parsed, key=lambda x: x["start"])


def meet_link(ev):
    text = " ".join([ev.get("url", ""), ev.get("description", ""), ev.get("location", "")])
    m = re.search(r"https://meet\.google\.com/[A-Za-z0-9\-]+", text)
    return m.group(0) if m else "-"


def fmt_event(ev):
    date_str = ev["start"].strftime("%d %b %Y, %H:%M WIB") if not ev["all_day"] else ev["start"].strftime("%d %b %Y")
    desc = ev["description"]
    if len(desc) > 140:
        desc = desc[:137] + "..."
    loc = ev["location"] if ev["location"] != "-" else ("Google Meet" if meet_link(ev) != "-" else "-")
    return (
        f"📄 : {ev['summary']}\n"
        f"📖 : {desc}\n"
        f"🗓️ : {date_str}\n"
        f"📍 : {loc}\n"
        f"🖇️ : {meet_link(ev)}"
    )


def load_state():
    if STATE_PATH.exists():
        return json.loads(STATE_PATH.read_text())
    return {"sent": []}


def save_state(st):
    STATE_PATH.write_text(json.dumps(st))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ics-url", required=True)
    ap.add_argument("--mode", choices=["daily", "alerts30", "alerts10"], required=True)
    ap.add_argument("--tolerance-min", type=float, default=1.0, help="Minute tolerance for alerts (default: 1)")
    args = ap.parse_args()

    with urllib.request.urlopen(args.ics_url, timeout=20) as r:
        ics = r.read().decode("utf-8", errors="ignore")

    events = parse_events(ics)
    now = dt.datetime.now(TZ)

    if args.mode == "daily":
        today = now.date()
        todays = [e for e in events if e["start"].date() == today]
        if not todays:
            print("NO_EVENTS")
            return
        print("⏰ *[Reminder Meeting & Agenda]*")
        print("- Kegiatan hari ini\n")
        for ev in todays:
            print(fmt_event(ev))
            print()
        return

    target = 30 if args.mode == "alerts30" else 10
    tol = float(args.tolerance_min)
    state = load_state()
    sent = set(state.get("sent", []))

    for ev in events:
        if ev["all_day"]:
            continue
        diff = (ev["start"] - now).total_seconds() / 60
        if target - tol <= diff <= target + tol:
            key = f"{args.mode}:{ev['uid']}:{ev['start'].isoformat()}"
            if key in sent:
                print("NO_EVENTS")
                return
            print("⏰ *[Reminder Meeting & Agenda]*")
            print(f"- {target} menit sebelum meeting/agenda dimulai\n")
            print(fmt_event(ev))
            sent.add(key)
            state["sent"] = list(sent)[-500:]
            save_state(state)
            return

    print("NO_EVENTS")


if __name__ == "__main__":
    main()
