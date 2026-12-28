#!/usr/bin/env python3
"""What?! video database: data/videos.csv, one row per video per app. Plain Python, no installs.
  db.py due                                rows that need a 24h / 72h / 7d check now, or have a gap
  db.py add post_id=.. app=.. key=value..  new row (book a post -> add its row, with pred_72h and pred_why)
  db.py set <post_id> <24h|72h|7d|info> key=value..   e.g. set 6b28.. 72h views=1020 likes=9 stay=54 watched=62
  db.py buffer <file.json>                 fill every due TikTok/Instagram number from a saved Buffer list_posts result (includeMetrics)
  db.py score                              fill score_72h and verdict (72h views / that app's 14-day median)
  db.py review [app]                       median score by every feature, with sample sizes
  db.py predict                            guess vs result
  db.py show <app>                         short list
Checkpoint fields: views stay watched likes comments shares saves subs. A number we can't get = "NA", with the reason in data_note.
stay = viewed-vs-swiped %. On YouTube: engagedViews / views * 100 (YouTube Analytics). It matched Studio within ~4 points.
watched = average % watched. On TikTok/Instagram: Buffer averageTimeWatched / length * 100."""
import csv, os, sys, statistics as st
from datetime import datetime, timedelta, timezone
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'videos.csv')
INFO = ['post_id', 'app', 'video', 'title', 'posted_sast', 'length_s', 'rule', 'category', 'character', 'language', 'frame1',
        'first_words', 'twists', 'ending', 'music', 'voice', 'caption_question', 'series_part', 'experiment', 'pred_72h', 'pred_why']
MET = ['views', 'stay', 'watched', 'likes', 'comments', 'shares', 'saves', 'subs']
CP = {'24h': 24, '72h': 72, '7d': 168}
COLS = INFO + [f'{m}_{c}' for c in CP for m in MET] + ['score_72h', 'verdict', 'data_note', 'yt_id']
SAST = timezone(timedelta(hours=2))

def load():
    return list(csv.DictReader(open(P, newline=''))) if os.path.exists(P) else []
def save(rows):
    rows.sort(key=lambda r: r['posted_sast'])
    with open(P, 'w', newline='') as f:
        w = csv.DictWriter(f, COLS); w.writeheader(); w.writerows([{c: r.get(c, '') for c in COLS} for r in rows])
def when(r): return datetime.strptime(r['posted_sast'], '%Y-%m-%d %H:%M').replace(tzinfo=SAST)
def num(x):
    try: return float(x)
    except (TypeError, ValueError): return None
def kv(args):
    d = dict(a.split('=', 1) for a in args)
    return d
def find(rows, pid):
    m = [r for r in rows if r['post_id'].endswith(pid)]
    if len(m) != 1: sys.exit(f'{len(m)} rows match {pid}')
    return m[0]
def score(rows):
    for r in rows:
        v = num(r['views_72h']); r['score_72h'] = r['verdict'] = ''
        if v is None: continue
        end = when(r) + timedelta(hours=72)
        pool = [num(x['views_72h']) for x in rows if x['app'] == r['app'] and num(x['views_72h']) is not None
                and end - timedelta(days=14) <= when(x) <= end]
        if len(pool) < 3: r['verdict'] = 'too few'; continue
        s = v / st.median(pool); r['score_72h'] = f'{s:.2f}'
        r['verdict'] = 'HIT' if s >= 2 else 'FLOP' if s <= .5 else 'normal'
def bucket(r, f):
    if f == 'length_s':
        n = num(r[f]); return '<20' if n < 20 else '20-30' if n <= 30 else '30-45' if n <= 45 else '45+'
    if f == 'post_hour':
        h = when(r).hour; return f'{h//4*4:02d}-{h//4*4+4:02d}'
    if f == 'grandma': return 'yes' if 'Grandma' in r['character'] or 'Gogo' in r['character'] or 'Ouma' in r['character'] else 'no'
    return r[f]

if __name__ == '__main__':
    a = sys.argv[1:] or ['help']; rows = load(); now = datetime.now(SAST)
    if a[0] == 'add':
        d = kv(a[1:]); bad = set(d) - set(COLS)
        if bad: sys.exit(f'unknown fields {bad}')
        if any(r['post_id'] == d['post_id'] for r in rows): sys.exit('already there')
        gaps = [c for c in INFO if not d.get(c)]
        rows.append(d); save(rows); print('added', '| STILL EMPTY: ' + ', '.join(gaps) if gaps else '')
    elif a[0] == 'set':
        r = find(rows, a[1]); cp = '' if a[2] == 'info' else '_' + a[2]
        for k, v in kv(a[3:]).items():
            c = k if k in ('data_note',) else k + cp
            if c not in COLS: sys.exit(f'unknown field {c}')
            r[c] = (r[c] + ' ' + v).strip() if c == 'data_note' else v
        score(rows); save(rows); print('ok', r['video'], r['app'], r['score_72h'], r['verdict'])
    elif a[0] == 'buffer':
        import json, re
        s = open(a[1]).read(); s = s[s.index('{"edges"'):]
        for e in json.JSONDecoder().raw_decode(s)[0]['edges']:
            n = e['node']; r = next((x for x in rows if x['post_id'] == n['id']), None)
            if not r: print('NO ROW', n['id'], n['channelService'], n['text'][:40]); continue
            if n.get('sentAt'):
                r['posted_sast'] = datetime.fromisoformat(n['sentAt'].replace('Z', '+00:00')).astimezone(SAST).strftime('%Y-%m-%d %H:%M')
            m = {x['type']: x['value'] for x in n.get('metrics') or []}
            if r['app'] == 'youtube' or not m: continue
            at = datetime.fromisoformat(n['metricsUpdatedAt'].replace('Z', '+00:00'))
            age = (at - when(r)).total_seconds() / 3600
            wt = m.get('averageTimeWatched')
            v = {'views': m.get('views', 'NA'), 'stay': 'NA', 'watched': round(wt / float(r['length_s']) * 100) if wt else 'NA', 'likes': m.get('reactions', 'NA'),
                 'comments': m.get('comments', 'NA'), 'shares': m.get('shares', 'NA'), 'saves': m.get('saves', 'NA'), 'subs': 'NA'}
            for c, h in CP.items():  # Buffer refreshes once a day, so accept a reading from 0.8x the checkpoint age
                if age >= h * .8 and not r[f'views_{c}']:
                    for q in MET: r[f'{q}_{c}'] = str(v[q])
                    r['data_note'] = (r['data_note'] + f' {c} read from Buffer at {age:.0f} h.').strip(); print(r['app'], r['video'], c, f'{age:.0f}h', v)
        score(rows); save(rows)
    elif a[0] == 'due':
        for r in rows:
            age = (now - when(r)).total_seconds() / 3600
            for c, h in CP.items():
                miss = [m for m in MET if not r[f'{m}_{c}']]
                if age >= h and miss: print(r['post_id'], r['yt_id'], r['app'], r['video'], c, f'(age {age:.0f} h) missing:', ' '.join(miss))
            g = [c for c in INFO if not r[c]]
            if g: print(r['post_id'], r['app'], r['video'], 'EMPTY:', ' '.join(g))
    elif a[0] == 'score':
        score(rows); save(rows)
        for app in ('youtube', 'tiktok', 'instagram'):
            print(app, [f"{r['video']} {r['score_72h']} {r['verdict']}" for r in rows if r['app'] == app and r['verdict'] not in ('', 'normal')])
    elif a[0] == 'review':
        for f in ['grandma', 'category', 'character', 'length_s', 'language', 'ending', 'music', 'voice', 'twists', 'series_part', 'post_hour', 'experiment', 'app']:
            g = {}
            for r in rows:
                if num(r['score_72h']) and (len(a) < 2 or r['app'] == a[1]): g.setdefault(bucket(r, f), []).append(r)
            print(f'\n{f}:', ' | '.join(f"{k}: score {st.median(num(x['score_72h']) for x in v):.2f}"
                + (f", stay {st.median(s):.0f}%" if (s := [num(x['stay_72h']) for x in v if num(x['stay_72h'])]) else '') + f' (n={len(v)})'
                for k, v in sorted(g.items(), key=lambda t: -st.median(num(x['score_72h']) for x in t[1]))))
    elif a[0] == 'predict':
        for r in rows:
            p, v = num(r['pred_72h']), num(r['views_72h'])
            if p and v: print(r['posted_sast'][:10], r['app'], r['video'], f'guess {p:.0f} got {v:.0f} ({v/p:.2f}x)')
    elif a[0] == 'show':
        for r in rows:
            if len(a) < 2 or r['app'] == a[1]: print(r['posted_sast'], r['app'][:2], r['video'], '|', r['views_72h'] or r['views_24h'], r['stay_72h'], r['watched_72h'], r['score_72h'], r['verdict'])
    else: print(__doc__)
