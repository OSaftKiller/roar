"""Check effective landed titles (mod files + vanilla files not overridden by the mod):
missing capitals, provinces with several baronies, baronies on provinces without pixels, hegemonies."""
import glob, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdxblocks import read

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
VAN = r'C:/Program Files (x86)/Steam/steamapps/common/Crusader Kings III/game'
present = set(map(int, open(os.path.join(HERE, 'data', 'present_provinces.txt')).read().split()))

files = {}
for f in glob.glob(VAN + '/common/landed_titles/*.txt'): files[os.path.basename(f)] = ('vanilla', f)
for f in glob.glob(ROOT + '/common/landed_titles/*.txt'): files[os.path.basename(f)] = ('mod', f)
titles = set(); caps = []; bprov = collections.defaultdict(list); per_file = {}
for n, (src, f) in sorted(files.items()):
    t = re.sub(r'#[^\n]*', '', read(f))
    ts = re.findall(r'\b([hekdcb]_[A-Za-z0-9_\-]+)\s*=\s*\{', t)
    titles.update(ts)
    per_file[n] = (src, len(ts))
    for m in re.finditer(r'\b([hekdcb]_[\w\-]+)\s*=\s*\{[^{}]*?capital\s*=\s*([\w\-]+)', t):
        caps.append((n, m.group(1), m.group(2)))
    for b, p in re.findall(r'\b(b_[\w\-]+)\s*=\s*\{[^{}]*?province\s*=\s*(\d+)', t):
        bprov[int(p)].append((b, n))
miss = [(n, t, c) for n, t, c in caps if c not in titles]
dup = {p: v for p, v in bprov.items() if len(v) > 1}
nopix = [(v[0][0], p) for p, v in bprov.items() if p not in present]
print('files:', ', '.join(f'{n}({s},{c})' for n, (s, c) in per_file.items()))
print('hegemonies:', sorted(t for t in titles if t.startswith('h_')))
print('missing capitals:', len(miss), collections.Counter(n for n, _, _ in miss), miss[:8])
print('provinces with several baronies:', len(dup), list(dup.items())[:5])
print('baronies on provinces without pixels:', len(nopix), nopix[:8])
print('provinces with pixels but no barony:', len(present - set(bprov)))
