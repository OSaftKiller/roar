"""Find administrative-realm rulers (meritocratic/celestial/administrative governments) who at a start
date hold counties inside duchies that have no holder. Administrative AI only hands out land as
duchy governorships, so such counties stay stuck in the ruler's domain.
python check_admin_domains.py [YYYY.M.D]"""
import re, glob, sys, os
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdxblocks import read, blocks
V = 'C:/Program Files (x86)/Steam/steamapps/common/Crusader Kings III/game'
D = tuple(map(int, (sys.argv[1] if len(sys.argv) > 1 else '1178.10.1').split('.')))
ADMIN = {'meritocratic_government', 'celestial_government', 'administrative_government', 'japan_administrative_government'}
def eff(sub):
    f = {os.path.basename(x): x for x in glob.glob(V + '/' + sub + '/*.txt')}
    f.update({os.path.basename(x): x for x in glob.glob(sub + '/*.txt')}); return list(f.values())
def span(t, s):
    j = s; d = 1
    while d: d += (t[j] == '{') - (t[j] == '}'); j += 1
    return j
duchy_of = {}
for f in eff('common/landed_titles'):
    t = re.sub(r'#[^\n]*', '', read(f))
    for dm in re.finditer(r'\b(d_[\w\-]+)\s*=\s*\{', t):
        for c in re.findall(r'\b(c_[\w\-]+)\s*=\s*\{', t[dm.end():span(t, dm.end())]): duchy_of[c] = dm.group(1)
state = defaultdict(dict)
for f in eff('history/titles'):
    t = read(f)
    for k, a, b in blocks(t):
        body = t[a:b]
        for m in re.finditer(r'(\d+)\.(\d+)\.(\d+)\s*=\s*\{', body):
            dd = tuple(map(int, m.groups()))
            if dd > D: continue
            s = body[m.end():span(body, m.end())]
            for key in ('holder', 'government', 'liege'):
                mm = re.search(r'\b%s\s*=\s*"?(\w+)' % key, s)
                if mm: state[k][key] = (dd, mm.group(1))
held = defaultdict(list)
for k, s in state.items():
    if 'holder' in s and s['holder'][1] != '0': held[s['holder'][1]].append(k)
for who, ts in sorted(held.items()):
    gov = next((state[t]['government'][1] for t in ts if 'government' in state[t]), None)
    if gov not in ADMIN: continue
    stuck = [c for c in ts if c.startswith('c_') and duchy_of.get(c) and state[duchy_of[c]].get('holder', (0, '0'))[1] == '0']
    if len(stuck) >= 2:
        top = max(ts, key=lambda x: 'bdcke'.find(x[0]))
        print(who, top, gov, 'counties in duchies without holder:', len(stuck), sorted({duchy_of[c] for c in stuck}))
