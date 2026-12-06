#!/usr/bin/env python3
"""Cross-checks finished scores AND stale kick-offs in data/football-full.json against BBC Sport (independent source).
Flags: score mismatch, BBC says finished but data isn't, data says scheduled but kick-off passed >3h ago and BBC has no live/finished record.
Usage: audit_scores_bbc.py [--days 10]   (exit 1 on any finding unless --warn)"""
import re, json, sys, datetime as dt, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, 'scripts')
from audit_times_bbc import same, COMP
def find(o):
    if isinstance(o, dict):
        if 'eventGroups' in o: return o
        for v in o.values():
            r = find(v)
            if r: return r
    elif isinstance(o, list):
        for v in o:
            r = find(v)
            if r: return r
def utc(x):
    z = dt.datetime.fromisoformat(x.replace('Z', '+00:00'))
    return z if z.tzinfo else z.replace(tzinfo=dt.timezone.utc)
def fetch_day(ymd):
    req = urllib.request.Request(f'https://www.bbc.com/sport/football/scores-fixtures/{ymd}', headers={'User-Agent': 'Mozilla/5.0'})
    s = urllib.request.urlopen(req, timeout=40).read().decode('utf-8', 'replace')
    m = re.search(r'window\.__INITIAL_DATA__="(.*?)";</script>', s, re.S)
    if not m: return []
    x = find(json.loads(json.loads('"' + m.group(1) + '"')))
    out = []
    for g in (x or {}).get('eventGroups', []):
        for sg in g['secondaryGroups']:
            for e in sg['events']:
                h, a = e['home'], e['away']
                out.append(dict(h=h['fullName'], hs=h['shortName'], a=a['fullName'], as_=a['shortName'], t=e['startDateTime'], st=e['status'],
                                hsc=h.get('score'), asc=a.get('score'), lab=e['eventGroupingLabel']))
    return out
def main():
    days = 10
    if '--days' in sys.argv: days = int(sys.argv[sys.argv.index('--days') + 1])
    d = json.load(open('data/football-full.json', encoding='utf-8'))
    now = dt.datetime.now(dt.timezone.utc)
    ds = [(now + dt.timedelta(days=i)).strftime('%Y-%m-%d') for i in range(-days, 2)]
    def safe(x):
        for _ in range(3):
            try: return fetch_day(x)
            except Exception: pass
        print('fetch fail', x, file=sys.stderr); return []
    with ThreadPoolExecutor(6) as ex: bbc = [e for r in ex.map(safe, ds) for e in r]
    bad = []; checked = 0
    for code in COMP:
        mm = d['matches'][code]
        ms = mm if isinstance(mm, list) else (mm.get('results', []) + mm.get('fixtures', []))
        for m in ms:
            t = dt.datetime.fromisoformat(m['utcDate'].replace('Z', '+00:00'))
            if not (now - dt.timedelta(days=days) <= t <= now + dt.timedelta(hours=30)): continue
            h, a = m['homeTeam'], m['awayTeam']
            c = [b for b in bbc if abs((utc(b['t']) - t).total_seconds()) < 86400
                 and (same(h['name'], b['h']) or same(h['shortName'], b['hs'])) and (same(a['name'], b['a']) or same(a['shortName'], b['as_']))]
            if not c: continue
            b = c[0]; checked += 1
            ft = m['score']['fullTime']
            if b['st'] == 'PostEvent':
                if m['status'] != 'FINISHED': bad.append(('BBC finished, data not', code, h['shortName'], a['shortName'], m['utcDate'], m['status'], f"{b['hsc']}-{b['asc']}"))
                elif (str(ft['home']), str(ft['away'])) != (str(b['hsc']), str(b['asc'])): bad.append(('SCORE', code, h['shortName'], a['shortName'], m['utcDate'], f"data {ft['home']}-{ft['away']}", f"BBC {b['hsc']}-{b['asc']}"))
            elif m['status'] in ('TIMED', 'SCHEDULED') and t < now - dt.timedelta(hours=3):
                bad.append(('STALE (kick-off long past)', code, h['shortName'], a['shortName'], m['utcDate'], m['status'], b['st']))
    print(f'checked {checked}, findings {len(bad)}')
    for x in bad: print(*x)
    sys.exit(1 if bad and '--warn' not in sys.argv else 0)
if __name__ == '__main__': main()
