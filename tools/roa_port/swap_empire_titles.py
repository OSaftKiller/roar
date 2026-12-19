"""Replace empire blocks in ROAR's 00_landed_titles.txt with the vanilla 1.21 blocks.

ROAR's European titles are an older vanilla state, while the European title history
still loads from vanilla 1.21, so lieges/holders do not match. Only empires whose
baronies sit on the same provinces as in vanilla are swapped.
python swap_empire_titles.py e_germany [e_x ...] [--apply]"""
import re, sys, glob, os
from collections import Counter
VAN = 'C:/Program Files (x86)/Steam/steamapps/common/Crusader Kings III/game/common/landed_titles/00_landed_titles.txt'
MOD = 'common/landed_titles/00_landed_titles.txt'

def read(p): return open(p, encoding='utf-8-sig', errors='replace').read().replace('\r\n', '\n')
def span(t, key):
    m = re.search(r'(?m)^' + key + r'\s*=\s*\{', t)
    if not m: raise SystemExit('no top-level ' + key)
    j = t.index('{', m.start()) + 1; d = 1
    while d:
        c = t[j]
        if c == '#': j = t.index('\n', j); continue
        d += (c == '{') - (c == '}'); j += 1
    return m.start(), j
def baronies(txt): return dict(re.findall(r'\b(b_[\w\-]+)\s*=\s*\{\s*province\s*=\s*(\d+)', re.sub(r'#[^\n]*', '', txt)))
def titles(txt): return set(re.findall(r'\b([ekdcb]_[\w\-]+)\s*=\s*\{', re.sub(r'#[^\n]*', '', txt)))

vt, mt = read(VAN), read(MOD)
others = ''.join(read(f) for f in glob.glob('common/landed_titles/*.txt') if os.path.basename(f) != os.path.basename(MOD))
present = set(open('tools/roa_port/data/present_provinces.txt').read().split())
emps = [a for a in sys.argv[1:] if not a.startswith('--')]
new = mt
for e in emps:   # swap all together, then validate the result as a whole
    va, vb = span(vt, e); ma, mb = span(new, e)
    blk = vt[va:vb].replace(e + ' = {', e + ' = { # roa 1.21: vanilla 1.21 block (ROAR had an older vanilla state; European history loads from vanilla 1.21)', 1)
    new = new[:ma] + blk + new[mb:]
def all_b(txt): return re.findall(r'\b(b_[\w\-]+)\s*=\s*\{\s*province\s*=\s*(\d+)', re.sub(r'#[^\n]*', '', txt))
before, after = all_b(mt + others), all_b(new + others)
cb, cp = Counter(b for b, p in after), Counter(p for b, p in after)
dup_b = [b for b, n in cb.items() if n > 1]; dup_p = [p for p, n in cp.items() if n > 1]
lost_p = sorted(set(p for b, p in before) - set(p for b, p in after), key=int)
new_p = sorted(set(p for b, p in after) - set(p for b, p in before), key=int)
nopix = [p for p in new_p if p not in present]
t_before = titles(mt + others); t_after = titles(new + others)
print('baronies before', len(before), 'after', len(after))
print('duplicate baronies', dup_b[:20]); print('provinces used twice', dup_p[:20])
print('provinces no longer used', lost_p); print('newly used provinces', new_p, 'without pixels', nopix)
print('titles dropped', sorted(t for t in t_before - t_after if not t.startswith('b_')))
print('titles added', len(t_after - t_before))
bad = dup_b or dup_p or nopix
if '--apply' in sys.argv and not bad:
    open(MOD, 'w', encoding='utf-8-sig', newline='\n').write(new); print('written', MOD)
print('CHECKS FAILED' if bad else 'checks ok')
