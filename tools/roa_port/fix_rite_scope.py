"""In 1.21 the root scope of doctrine/tenet piety_cost is a Rite: has_doctrine -> rite_has_doctrine / rite_has_tenet
(only inside piety_cost blocks of common/religion/doctrine_types and tenet_types)."""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdxblocks import read, blocks

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
VAN = r'C:/Program Files (x86)/Steam/steamapps/common/Crusader Kings III/game'
tenets = set()
for f in glob.glob(VAN + '/common/religion/tenet_types/*.txt') + glob.glob(ROOT + '/common/religion/tenet_types/*.txt'):
    tenets.update(k for k, _, _ in blocks(read(f)))

total = 0
for f in glob.glob(ROOT + '/common/religion/doctrine_types/*.txt') + glob.glob(ROOT + '/common/religion/tenet_types/*.txt'):
    t = open(f, encoding='utf-8-sig').read(); out = []; pos = 0; n = 0
    for m in re.finditer(r'piety_cost\s*=\s*\{', t):
        if m.start() < pos: continue
        j = m.end(); d = 1
        while d and j < len(t):
            d += (t[j] == '{') - (t[j] == '}'); j += 1
        pc = t[m.start():j]
        def rep(mm):
            global n
            n += 1
            return ('rite_has_tenet = ' if mm.group(1) in tenets else 'rite_has_doctrine = ') + mm.group(1)
        pc2 = re.sub(r'(?<!rite_)\bhas_doctrine\s*=\s*(\w+)', rep, pc)
        out.append(t[pos:m.start()]); out.append(pc2); pos = j
    out.append(t[pos:])
    if n:
        open(f, 'w', encoding='utf-8-sig', newline='').write(''.join(out)); total += n
        print(f'{os.path.relpath(f, ROOT)}: {n}')
print('total', total)
