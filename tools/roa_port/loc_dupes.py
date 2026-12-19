"""Find duplicate localization keys (english) between mod and vanilla.
report: python loc_dupes.py          apply: python loc_dupes.py --apply
Rules (see PORT_1.21.md):
 - mod key == vanilla key, same text  -> delete mod line
 - mod key == vanilla key, other text -> move mod line to replace/zz_roa_121_loc_overrides_l_english.yml
 - key twice inside the mod            -> keep the copy that loads last (file path order), delete the others;
                                          files in replace/ are not touched
Vanilla files overridden by a mod file with the same path are ignored."""
import glob, os, re, sys, collections
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
VAN = 'C:/Program Files (x86)/Steam/steamapps/common/Crusader Kings III/game'
LANG = 'english'
KEY = re.compile(r'^[ \t]*([^\s:#"]+):\d*[ \t]+"(.*)"[ \t]*(#.*)?$')
OVR = 'localization/%s/replace/zz_roa_121_loc_overrides_l_%s.yml' % (LANG, LANG)

def files(base):
    out = {}
    for f in glob.glob(base + '/localization/%s/**/*.yml' % LANG, recursive=True):
        out[os.path.relpath(f, base).replace('\\', '/')] = f
    return out

def parse(path):
    res = []
    with open(path, encoding='utf-8-sig', errors='replace') as fh:
        for i, l in enumerate(fh.read().split('\n')):
            m = KEY.match(l.rstrip('\r'))
            if m: res.append((m.group(1), m.group(2).strip(), i))
    return res

mf, vf = files(ROOT), files(VAN)
van = {}
for rel, f in vf.items():
    if rel in mf or '/replace/' in rel: continue
    for k, v, i in parse(f): van.setdefault(k, v)
mod = collections.defaultdict(list)      # key -> [(rel, value, line)]
rep = set()
for rel in sorted(mf):
    if rel == OVR: continue
    for k, v, i in parse(mf[rel]):
        if '/replace/' in rel: rep.add(k)
        else: mod[k].append((rel, v, i))

delete = collections.defaultdict(set)    # rel -> line numbers
move = []                                # (key, raw line)
stats = collections.Counter()
for k, occ in mod.items():
    keep = occ[-1]                       # last loaded copy inside the mod
    for rel, v, i in occ[:-1]:
        delete[rel].add(i); stats['mod_dupe_removed'] += 1
    if k in van:
        rel, v, i = keep
        if v == van[k] or k in rep:
            delete[rel].add(i); stats['same_as_vanilla_removed' if v == van[k] else 'already_in_replace_removed'] += 1
        else:
            delete[rel].add(i); move.append((k, rel, i)); stats['moved_to_replace'] += 1
print(dict(stats))
if '--apply' in sys.argv:
    raw = {}
    for k, rel, i in move:
        lines = open(mf[rel], encoding='utf-8-sig').read().split('\n')
        raw[(rel, i)] = lines[i].rstrip('\r').strip()
    for rel, idx in delete.items():
        text = open(mf[rel], encoding='utf-8-sig').read()
        nl = '\r\n' if '\r\n' in text else '\n'
        lines = text.split('\n')
        lines = [l for j, l in enumerate(lines) if j not in idx]
        with open(mf[rel], 'w', encoding='utf-8-sig', newline='') as fh:
            fh.write('\n'.join(lines))
    if move:
        p = os.path.join(ROOT, OVR)
        old = open(p, encoding='utf-8-sig').read().split('\n')[1:] if os.path.exists(p) else []
        body = ['l_%s:' % LANG, ' # roa 1.21: mod texts that differ from vanilla keys (moved here to override without duplicates)']
        body += [x for x in old if x.strip() and 'roa 1.21: mod texts' not in x]
        body += [' ' + raw[(rel, i)] for k, rel, i in sorted(move)]
        with open(p, 'w', encoding='utf-8-sig', newline='\n') as fh:
            fh.write('\n'.join(body) + '\n')
    print('files changed', len(delete))
