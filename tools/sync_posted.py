#!/usr/bin/python3
# Sync tools/live.json "posted" from the Grok bot's posted.txt files in the IG Visual Assets posting folder (2026-11-21).
# A vote counts as posted when its CAROUSEL folder (<day>/<NN>_<HHMM>_CAROUSEL_vote-<NN>-<juror-id>/) has a posted.txt
# ("posted: 2026-11-21 12:00 CET" / "link: https://www.instagram.com/p/.../") and no error.txt.
# Prints what changed; exit code 0 = nothing new, 10 = live.json updated (then run build_data.py vote --prod and push),
# 2 = a posted.txt could not be read, 3 = a vote slot passed with no posted.txt (MISSING LOG lines).
#   python3 tools/sync_posted.py [--dry]
import datetime, glob, json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IG = os.path.expanduser('~/Library/CloudStorage/GoogleDrive-tomo@kometodesign.com/Shared drives/TW Media Design/'
                        '05 - Total Player/Total Player 2026/IG Visual Assets')
LIVE = os.path.join(R, 'tools', 'live.json')
live = json.load(open(LIVE, encoding='utf-8')); posted = live.setdefault('posted', {})
found, changes, unread = {}, [], []
for f in sorted(glob.glob(os.path.join(IG, '*', '*_CAROUSEL_vote-*', 'posted.txt'))):
    d = os.path.dirname(f)
    if os.path.exists(os.path.join(d, 'error.txt')): print('skip (error.txt):', os.path.relpath(d, IG)); continue
    m = re.search(r'_CAROUSEL_vote-\d+-(.+)$', os.path.basename(d))
    if not m: continue
    jid = re.sub(r'-(men|women)$', '', m.group(1))   # media outlets post a 2nd carousel <id>-men (2026-11-29)
    if jid != m.group(1) and jid in posted: continue
    txt = open(f, encoding='utf-8').read()
    # The bot's wording varies: "posted: 2026-11-21 12:00 CET" (11-21), "Objavljeno 22.11.2026 12:00 CET" (Croatian, 11-22);
    # the link line was "link: …", then "instagram: …", then "Instagram: …". Take the first date + time on any line,
    # ISO (yyyy-mm-dd) or dd.mm.yyyy, and the first instagram.com post/reel URL anywhere in the file.
    t = re.search(r'(\d{4})-(\d{2})-(\d{2})\s+(\d{1,2}):(\d{2})\s*(CET|CEST)?', txt)
    if t: y, mo, dd, hh, mm, tz = t.groups()
    else:
        t = re.search(r'(\d{1,2})\.(\d{1,2})\.(\d{4})\.?\s+(\d{1,2}):(\d{2})\s*(CET|CEST)?', txt)
        if t: dd, mo, y, hh, mm, tz = t.groups()
    l = re.search(r'https?://(?:www\.)?instagram\.com/(?:p|reel)/[^\s/]+/?', txt)
    if not t:
        print('WARNING: cannot read the time in', os.path.relpath(f, IG)); unread.append(jid); continue
    off = '+02:00' if (tz or 'CET') == 'CEST' else '+01:00'
    found[jid] = {'at': '%s-%02d-%02dT%02d:%s:00%s' % (y, int(mo), int(dd), int(hh), mm, off), 'ig': l.group(0) if l else None}
    if not l: print('WARNING: no Instagram post link in', os.path.relpath(f, IG))
for jid, v in found.items():
    if posted.get(jid) != v:
        changes.append('%s %s %s' % ('update' if jid in posted else 'NEW', jid, v)); posted[jid] = v
# H2H games (added 11-24, user: the live page should show "live" on the ongoing vote): a game turns 'live' once its
# VOTE NOW story slot (the HHMM in its posting folder name) is 5+ minutes past. These stories are posted by hand (poll
# sticker), so posted.txt is optional; if one exists, its first instagram.com/stories link becomes the game's story link.
# 'result' (with pa/pb) is set by the exports chat when the poll numbers arrive; this never touches it.
CET = datetime.timezone(datetime.timedelta(hours=1))
now_h = datetime.datetime.fromisoformat(os.environ['TPAX_NOW']) if os.environ.get('TPAX_NOW') else datetime.datetime.now(CET)   # TPAX_NOW: test override
for d in sorted(glob.glob(os.path.join(IG, '*', '*_STORY-MANUAL_h2h-*'))):
    m = re.search(r'(\d{4}-\d{2}-\d{2})_\w+$', os.path.basename(os.path.dirname(d)))
    n = re.match(r'\d+_(\d{2})(\d{2})_STORY-MANUAL_h2h-(men|women)-(qf\d|sf\d|f|bf)-', os.path.basename(d))
    if not (m and n): continue
    gid = ('m' if n.group(3) == 'men' else 'w') + '-' + n.group(4)
    start = datetime.datetime.fromisoformat('%sT%s:%s:00+01:00' % (m.group(1), n.group(1), n.group(2)))
    g = live.setdefault('h2h', {}).setdefault(gid, {})
    if g.get('state') in (None, 'next') and now_h >= start + datetime.timedelta(minutes=5):
        g['state'] = 'live'; changes.append('H2H %s live (slot %s)' % (gid, start.strftime('%a %d %b %H:%M')))
    # the IG poll ends 24 h after posting: 'closed' (site: "Poll closed", no Vote now). 30 min margin, as the story is
    # posted by hand and often goes up a little after its slot. 'result' (set by the exports chat) always wins.
    if g.get('state') == 'live' and now_h >= start + datetime.timedelta(hours=24, minutes=30):
        g['state'] = 'closed'; changes.append('H2H %s closed (poll over)' % gid)
    pt = os.path.join(d, 'posted.txt')
    if os.path.exists(pt) and not g.get('story'):
        sl = re.search(r'https?://(?:www\.)?instagram\.com/stories/[^\s]+', open(pt, encoding='utf-8').read())
        if sl: g['story'] = sl.group(0); changes.append('H2H %s story link %s' % (gid, sl.group(0)))
# 11-27: launchd cannot read the Google Drive folders (macOS privacy), so the schedule fallback uses the outbox's own
# jurors.json (slot per juror, no Drive access): a released juror whose slot is 7+ minutes past counts as posted on schedule.
try:
    for _j in json.load(open(os.path.expanduser('~/Developer/tpax-ig/outbox/jurors.json'), encoding='utf-8')):
        if _j.get('hold') or not _j.get('slot') or _j['id'] in posted: continue
        _d, _t = _j['slot'].split(' ')
        _s = datetime.datetime.fromisoformat('%sT%s:%s:00+01:00' % (_d[:10], _t[:2], _t[2:]))
        if now_h >= _s + datetime.timedelta(minutes=7):
            posted[_j['id']] = {'at': _s.isoformat(), 'ig': None}; changes.append('SCHEDULE %s posted at slot %s (no log)' % (_j['id'], _s.strftime('%a %d %b %H:%M')))
except Exception as _e: print('schedule fallback skipped:', _e)
for c in changes: print(c)
# Missing logs (added 11-22: the bot posted Tucak at 18:03 and never wrote posted.txt). A vote CAROUSEL folder whose slot
# (<yyyy-mm-dd>_<Day>/<NN>_<HHMM>_…) passed more than 20 minutes ago, with no posted.txt, no error.txt and no live.json entry,
# is printed as "MISSING LOG: <juror-id> <slot> <folder>" so the task can look for the post on Instagram itself.
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1)))  # CET: the whole voting period is in winter time
missing = []
for d in sorted(glob.glob(os.path.join(IG, '*', '*_CAROUSEL_vote-*'))):
    m = re.search(r'(\d{4}-\d{2}-\d{2})_\w+$', os.path.basename(os.path.dirname(d)))
    n = re.match(r'\d+_(\d{2})(\d{2})_CAROUSEL_vote-\d+-(.+)$', os.path.basename(d))
    if not (m and n): continue
    jid = re.sub(r'-(men|women)$', '', n.group(3))
    # a vote counts as handled once it has a link (a repost done by hand clears ig until its link is found)
    if (jid in posted and posted[jid].get('ig')) or any(os.path.exists(os.path.join(d, x)) for x in ('posted.txt', 'error.txt')): continue
    slot = datetime.datetime.fromisoformat('%sT%s:%s:00+01:00' % (m.group(1), n.group(1), n.group(2)))
    # 11-27 (user: the page must stay current without tokens): no log 7+ minutes after the slot = posted on schedule.
    # The link stays empty until a posted.txt (or the user) supplies it; an error.txt above still blocks this.
    if now - slot > datetime.timedelta(minutes=7):
        posted[jid] = {'at': slot.isoformat(), 'ig': None}; changes.append('SCHEDULE %s posted at slot %s (no log)' % (jid, slot.strftime('%a %d %b %H:%M'))); print(changes[-1])
if not changes:
    print('nothing new: %d posted vote(s) %s' % (len(posted), sorted(posted)))
    # 3 = a vote slot passed with no posted.txt: look for the post on Instagram (task step 1b), don't call it 'nothing new'
    # 2 = a posted.txt could not be read: report it, don't call it 'nothing new'
    sys.exit(3 if missing else 2 if unread else 0)
if '--dry' not in sys.argv:
    json.dump(live, open(LIVE, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); print('live.json updated')
sys.exit(10)
