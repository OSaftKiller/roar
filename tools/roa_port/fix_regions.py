"""Clean geographical regions using the game's own error.log as ground truth.

Fixes two load errors:
  * "<tier> 'x' defined in region 'r' not found"     -> drop x from r
  * "Region 'r' has multiple entries for province 'p'" -> drop direct entries of r
    (provinces / counties / duchies / kingdoms) whose provinces are all covered
    by the region's other entries. Sub-region overlaps are only reported.

Region definitions are taken as the game loads them: vanilla + mod files, a mod
file with the same name replaces the vanilla one, files load in name order and
the last definition of a region wins. Corrected copies of the affected regions
are written to map_data/geographical_regions/zzz_roa_121_region_fixes.txt,
which loads last and therefore overrides them.

python fix_regions.py [error.log] [--apply]
"""
import glob, os, re, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdxblocks import read, blocks

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
VAN = 'C:/Program Files (x86)/Steam/steamapps/common/Crusader Kings III/game'
LOG = next((a for a in sys.argv[1:] if not a.startswith('--')), 'C:/Users/Stefan/Desktop/logs 1.21/error.log')
OUT_REL = 'map_data/geographical_regions/zzz_roa_121_region_fixes.txt'
LISTS = ('provinces', 'counties', 'duchies', 'kingdoms', 'empires', 'regions')

def effective(sub, pattern='*.txt'):
    files = {os.path.basename(f): f for f in glob.glob('%s/%s/%s' % (VAN, sub, pattern))}
    files.update({os.path.basename(f): f for f in glob.glob('%s/%s/%s' % (ROOT, sub, pattern))})
    return [files[k] for k in sorted(files)]

# --- landed titles: title -> provinces of its baronies
def strip(t): return re.sub(r'#[^\n]*', '', t)
title_prov = defaultdict(set)
for f in effective('common/landed_titles'):
    t = strip(read(f)); stack = []
    for m in re.finditer(r'([\w\-]+)\s*=\s*\{|\{|\}|province\s*=\s*(\d+)', t):
        tok = m.group(0)
        if m.group(2):
            for k in stack:
                if k and re.match(r'[ekdcbh]_', k): title_prov[k].add(int(m.group(2)))
        elif tok == '}':
            if stack: stack.pop()
        else:
            stack.append(m.group(1))

# --- regions
regions, origin = {}, {}
for f in effective('map_data/geographical_regions'):
    if f.replace('\\', '/').endswith(OUT_REL): continue
    t = read(f)
    for k, a, b in blocks(t):
        regions[k] = t[a:b]; origin[k] = f

def lists(body):
    res = {}
    for key in LISTS:
        m = re.search(r'\b%s\s*=\s*\{([^{}]*)\}' % key, strip(body))
        if m: res[key] = m.group(1).split()
    return res

def provs(kind, item, seen=()):
    if kind == 'provinces': return {int(item)} if item.isdigit() else set()
    if kind == 'regions':
        if item in seen or item not in regions: return set()
        out = set()
        for k, items in lists(regions[item]).items():
            for i in items: out |= provs(k, i, seen + (item,))
        return out
    return set(title_prov.get(item, ()))

# --- errors
missing, dupes = defaultdict(set), defaultdict(set)
for l in open(LOG, encoding='utf-8', errors='replace'):
    m = re.search(r"(?:duchy|county|kingdom|empire|barony) '([^']+)' defined in region '([^']+)' not found", l)
    if m: missing[m.group(2)].add(m.group(1))
    m = re.search(r"Region '([^']+)' ha(?:ve|s) multiple entries for the province '(\d+)'", l)
    if m: dupes[m.group(1)].add(int(m.group(2)))

ORDER = ['provinces', 'counties', 'duchies', 'kingdoms', 'empires']
fixed, report = {}, []
for r in sorted(set(missing) | set(dupes)):
    if r not in regions:
        report.append('region %s not found in files' % r); continue
    L = lists(regions[r])
    removed = []
    for k in ('counties', 'duchies', 'kingdoms', 'empires'):
        if k in L:
            keep = [i for i in L[k] if i not in missing[r]]
            removed += [i for i in L[k] if i in missing[r]]
            L[k] = keep
    if dupes[r]:
        # drop direct entries that are fully covered by the remaining entries, smallest tier first
        for k in ORDER:
            for item in list(L.get(k, [])):
                p = provs(k, item)
                if not p or not (p & dupes[r]): continue
                others = set()
                for k2, items in L.items():
                    for i2 in items:
                        if (k2, i2) != (k, item): others |= provs(k2, i2)
                if p <= others:
                    L[k].remove(item); removed.append(item)
        left = set()
        cnt = defaultdict(int)
        for k2, items in L.items():
            for i2 in items:
                for p in provs(k2, i2): cnt[p] += 1
        left = {p for p in dupes[r] if cnt[p] > 1}
        if left: report.append('%s: %d duplicate provinces remain (sub-region overlap)' % (r, len(left)))
    if not removed: continue
    body = regions[r]
    for k, items in L.items():
        if k == 'regions': continue
        body = re.sub(r'(\b%s\s*=\s*\{)[^{}]*(\})' % k,
                      lambda m: m.group(1) + '\n\t\t' + ' '.join(items) + '\n\t' + m.group(2), body, count=1)
    fixed[r] = (body, removed, os.path.relpath(origin[r], VAN if origin[r].startswith(VAN) else ROOT))

print('regions fixed', len(fixed), 'entries removed', sum(len(v[1]) for v in fixed.values()))
for line in report: print(' ', line)
if '--apply' in sys.argv:
    out = ['# roa 1.21: corrected copies of regions that referenced titles missing in ROAR',
           '# or listed provinces twice. Generated by tools/roa_port/fix_regions.py from error.log.',
           '# This file loads last, so these definitions override the originals.', '']
    for r, (body, removed, src) in sorted(fixed.items()):
        out.append('# from %s; removed: %s' % (src.replace('\\', '/'), ' '.join(removed)))
        out.append(body.strip()); out.append('')
    with open(os.path.join(ROOT, OUT_REL), 'w', encoding='utf-8-sig', newline='\n') as fh:
        fh.write('\n'.join(out))
    print('written', OUT_REL)
