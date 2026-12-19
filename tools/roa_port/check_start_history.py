"""Counties whose capital province has culture/rite only in dated blocks after a start date.
Usage: python check_start_history.py [YYYY.M.D]  (default 867.1.1)"""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdxblocks import read, blocks
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
VAN = r'C:/Program Files (x86)/Steam/steamapps/common/Crusader Kings III/game'
START = tuple(map(int, (sys.argv[1] if len(sys.argv) > 1 else '867.1.1').split('.')))
present = set(map(int, open(os.path.join(HERE, 'data', 'present_provinces.txt')).read().split()))
files = {}
for f in glob.glob(VAN + '/history/provinces/**/*.txt', recursive=True): files[os.path.relpath(f, VAN).replace('\\', '/')] = f
for f in glob.glob(ROOT + '/history/provinces/**/*.txt', recursive=True): files[os.path.relpath(f, ROOT).replace('\\', '/')] = f
has = {'culture': set(), 'rite': set()}
def scan(body, pid, depth_ok):
    clean = re.sub(r'#[^\n]*', '', body)
    # top-level keys of the province block
    inner = clean[clean.index('{') + 1: clean.rindex('}')]
    for k, a, b in blocks(inner):
        seg = inner[a:b]
        if re.match(r'\d+\.\d+\.\d+$', k):
            if tuple(map(int, k.split('.'))) <= START:
                for key in has:
                    if re.search(r'\b%s\s*=' % key, seg): has[key].add(pid)
        elif k in has:
            has[k].add(pid)
for rel, f in files.items():
    t = read(f)
    for k, a, b in blocks(t):
        if k.isdigit(): scan(t[a:b], int(k), True)
def span(t, start):
    j = start; d = 1
    while d: d += (t[j] == '{') - (t[j] == '}'); j += 1
    return j
res = {k: [] for k in has}
for f in glob.glob(ROOT + '/common/landed_titles/*.txt'):
    t = re.sub(r'#[^\n]*', '', read(f))
    for m in re.finditer(r'\b(c_[\w\-]+)\s*=\s*\{', t):
        provs = [int(p) for p in re.findall(r'province\s*=\s*(\d+)', t[m.end():span(t, m.end())])]
        if provs and provs[0] in present:
            for key in has:
                if provs[0] not in has[key]: res[key].append((m.group(1), provs[0]))
for key, v in res.items(): print(len(v), 'counties without', key, 'at', START, ':', v[:60])
