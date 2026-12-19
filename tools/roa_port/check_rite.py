"""List counties whose capital province gets no culture from the effective province history (mod + vanilla)."""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdxblocks import read, blocks
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
VAN = r'C:/Program Files (x86)/Steam/steamapps/common/Crusader Kings III/game'
present = set(map(int, open(os.path.join(HERE, 'data', 'present_provinces.txt')).read().split()))
files = {}
for f in glob.glob(VAN + '/history/provinces/**/*.txt', recursive=True): files[os.path.relpath(f, VAN).replace('\\', '/')] = f
for f in glob.glob(ROOT + '/history/provinces/**/*.txt', recursive=True): files[os.path.relpath(f, ROOT).replace('\\', '/')] = f
cult = set()
for rel, f in files.items():
    t = read(f)
    for k, a, b in blocks(t):
        if k.isdigit() and re.search(r'\b(rite|religion|faith)\s*=', re.sub(r'#[^\n]*', '', t[a:b])): cult.add(int(k))
res = []
def span(t, start):
    j = start; d = 1
    while d: d += (t[j] == '{') - (t[j] == '}'); j += 1
    return j
for f in glob.glob(ROOT + '/common/landed_titles/*.txt'):
    t = re.sub(r'#[^\n]*', '', read(f))
    for m in re.finditer(r'\b(c_[\w\-]+)\s*=\s*\{', t):
        provs = [int(p) for p in re.findall(r'province\s*=\s*(\d+)', t[m.end():span(t, m.end())])]
        if provs and provs[0] in present and provs[0] not in cult: res.append((m.group(1), provs[0]))
print(len(res), 'counties without rite:', res)
