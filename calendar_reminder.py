#!/usr/bin/env python3
import argparse
import datetime as dt
import json
import os
import pathlib
import sys
import urllib.parse
import urllib.request

WIB = dt.timezone(dt.timedelta(hours=7))
STATE_PATH = pathlib.Path('/home/anugra99/.openclaw/workspace/.calendar-reminder-state.json')


def load_creds(path):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def refresh_access_token(creds):
    data = urllib.parse.urlencode({
        'client_id': creds['client_id'],
        'client_secret': creds['client_secret'],
        'refresh_token': creds['refresh_token'],
        'grant_type': 'refresh_token',
    }).encode()
    req = urllib.request.Request('https://oauth2.googleapis.com/token', data=data)
    with urllib.request.urlopen(req, timeout=20) as r:
        body = json.loads(r.read().decode())
    return body['access_token']


def gcal_events(access_token, calendar_id, time_min, time_max):
    params = urllib.parse.urlencode({
        'singleEvents': 'true',
        'orderBy': 'startTime',
        'timeMin': time_min,
        'timeMax': time_max,
        'maxResults': '20',
    })
    url = f'https://www.googleapis.com/calendar/v3/calendars/{urllib.parse.quote(calendar_id, safe="")}/events?{params}'
    req = urllib.request.Request(url, headers={'Authorization': f'Bearer {access_token}'})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode()).get('items', [])


def to_wib_str(start_obj):
    if 'dateTime' in start_obj:
        d = dt.datetime.fromisoformat(start_obj['dateTime'].replace('Z', '+00:00')).astimezone(WIB)
        return d.strftime('%d %b %Y, %H:%M WIB'), d
    d = dt.datetime.fromisoformat(start_obj['date'] + 'T00:00:00+07:00')
    return d.strftime('%d %b %Y'), d


def extract_meet_link(ev):
    if ev.get('hangoutLink'):
        return ev['hangoutLink']
    for loc in ev.get('conferenceData', {}).get('entryPoints', []):
        if loc.get('uri', '').startswith('https://meet.google.com/'):
            return loc['uri']
    if str(ev.get('location', '')).startswith('https://meet.google.com/'):
        return ev['location']
    return '-'


def format_event(ev):
    when, _ = to_wib_str(ev.get('start', {}))
    title = ev.get('summary', '(Tanpa judul)')
    desc = (ev.get('description') or '-').strip().replace('\n', ' ')
    if len(desc) > 120:
        desc = desc[:117] + '...'
    loc = ev.get('location') or 'Google Meet'
    link = extract_meet_link(ev)
    return f"📄 : {title}\n📖 : {desc}\n🗓️ : {when}\n📍 : {loc}\n🖇️ : {link}"


def load_state():
    if STATE_PATH.exists():
        return json.loads(STATE_PATH.read_text(encoding='utf-8'))
    return {'sent': []}


def save_state(st):
    STATE_PATH.write_text(json.dumps(st), encoding='utf-8')


def sent_key(ev, kind):
    s = ev.get('start', {}).get('dateTime') or ev.get('start', {}).get('date')
    return f"{kind}:{ev.get('id')}:{s}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--mode', choices=['daily', 'alerts30', 'alerts10'], required=True)
    ap.add_argument('--creds', default='/home/anugra99/.openclaw/credentials/google-calendar-yosh.json')
    ap.add_argument('--calendar-id', default='primary')
    args = ap.parse_args()

    creds = load_creds(args.creds)
    token = refresh_access_token(creds)
    now = dt.datetime.now(dt.timezone.utc)

    if args.mode == 'daily':
        start = now.astimezone(WIB).replace(hour=0, minute=0, second=0, microsecond=0).astimezone(dt.timezone.utc)
        end = (start + dt.timedelta(days=1))
        events = gcal_events(token, args.calendar_id, start.isoformat().replace('+00:00', 'Z'), end.isoformat().replace('+00:00', 'Z'))
        if not events:
            print('NO_EVENTS')
            return
        print('⏰ *[Reminder Meeting & Agenda]*')
        print('- Kegiatan hari ini\n')
        for ev in events:
            print(format_event(ev))
            print('')
        return

    target = 30 if args.mode == 'alerts30' else 10
    window_start = now
    window_end = now + dt.timedelta(minutes=target + 2)
    events = gcal_events(token, args.calendar_id, window_start.isoformat().replace('+00:00', 'Z'), window_end.isoformat().replace('+00:00', 'Z'))
    state = load_state()
    sent = set(state.get('sent', []))
    sent_now = False
    for ev in events:
        start_obj = ev.get('start', {})
        if 'dateTime' not in start_obj:
            continue
        _, st_wib = to_wib_str(start_obj)
        diff = (st_wib - now.astimezone(WIB)).total_seconds() / 60
        if target - 1 <= diff <= target + 1:
            k = sent_key(ev, args.mode)
            if k in sent:
                continue
            print('⏰ *[Reminder Meeting & Agenda]*')
            print(f"- {target} menit sebelum meeting/agenda dimulai\n")
            print(format_event(ev))
            sent.add(k)
            sent_now = True
            break
    if not sent_now:
        print('NO_EVENTS')
    state['sent'] = list(sent)[-500:]
    save_state(state)


if __name__ == '__main__':
    main()
