#!/usr/bin/python3
# 12-10 safeguard: every vote marked posted in live.json must have its ballot in the live site data (data.json).
# Exit 4 + list when one is missing (sync_live.sh then shows a macOS notification, at most once an hour).
import json, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
posted = json.load(open(os.path.join(R, 'tools', 'live.json'), encoding='utf-8'))['posted']
site = {j['id'] for j in json.load(open(os.path.join(R, 'site', 'data', 'data.json'), encoding='utf-8'))['jurors']}
miss = sorted(set(posted) - site)
# 12-11: every photo the page uses must be pushed (players: big + m/ + s/ webp; jurors: webp)
import subprocess
D = json.load(open(os.path.join(R, 'site', 'data', 'data.json'), encoding='utf-8'))
tracked = set(subprocess.run(['git', '-C', R, 'ls-files', 'site/img'], capture_output=True, text=True).stdout.split())
need = [f'site/img/players/{v}{k}.webp' for k, p in D['players'].items() if p.get('photo') for v in ('', 'm/', 's/')]
need += [f'site/img/jurors/{j["id"]}.webp' for j in D['jurors'] if j.get('photo')]
noimg = [f for f in need if f not in tracked]
if noimg: print('SITE MISSING image(s):', ' '.join(noimg))
if miss: print('SITE MISSING posted vote(s):', ' '.join(miss))
if miss or noimg: sys.exit(4)
print('site ok: all %d posted votes on the page, all %d photos pushed' % (len(posted), len(need)))
