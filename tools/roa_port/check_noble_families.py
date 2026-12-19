"""List noble family titles (c_nf_*) with a holder at a date, grouped by liege.
Administrative governorships can only go to administrative characters, i.e. noble family members.
python check_noble_families.py [YYYY.M.D] [--vanilla]"""
import re, glob, sys, os
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdxblocks import read, blocks
V = 'C:/Program Files (x86)/Steam/steamapps/common/Crusader Kings III/game'
args = [a for a in sys.argv[1:] if not a.startswith('--')]
D = tuple(map(int, (args[0] if args else '1178.10.1').split('.')))
def eff(sub):
    f = {os.path.basename(x): x for x in glob.glob(V + '/' + sub + '/*.txt')}
    if '--vanilla' not in sys.argv: f.update({os.path.basename(x): x for x in glob.glob(sub + '/*.txt')})
    return list(f.values())
def span(t, s):
    j = s; d = 1
    while d: d += (t[j] == '{') - (t[j] == '}'); j += 1
    return j
st = defaultdict(dict)
for f in eff('history/titles'):
    t = read(f)
    for k, a, b in blocks(t):
        if not k.startswith('c_nf_'): continue
        body = t[a:b]
        for m in re.finditer(r'(\d+)\.(\d+)\.(\d+)\s*=\s*\{', body):
            dd = tuple(map(int, m.groups()))
            if dd > D: continue
            s = body[m.end():span(body, m.end())]
            for key in ('holder', 'liege', 'government'):
                mm = re.search(r'\b%s\s*=\s*"?(\w+)' % key, s)
                if mm: st[k][key] = mm.group(1)
by = defaultdict(list)
for k, s in st.items():
    if s.get('holder', '0') != '0': by[s.get('liege', '?')].append((k, s.get('government')))
for lg in sorted(by): print(lg, len(by[lg]), by[lg][:8])
