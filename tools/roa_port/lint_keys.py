import os
"""List keys used in mod scripts that 1.21 does not know and the mod does not define."""
import glob, os, re, pickle, collections, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from pdxblocks import read, blocks

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
LOGS = r'C:/Users/Stefan/Desktop/logs 1.21'
V = pickle.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'vtokens.pkl'), 'rb'))

engine = set()
for f in ['triggers.log', 'effects.log', 'event_targets.log', 'modifiers.log', 'on_actions.log']:
    t = open(f'{LOGS}/{f}', encoding='utf-8', errors='ignore').read()
    engine.update(re.findall(r'^([A-Za-z_][\w]*)\s+-', t, re.M))
    engine.update(re.findall(r'^Tag: ([A-Za-z_]\w*)', t, re.M))
    # templated modifiers -> regex
templates = []
for t in re.findall(r'^Tag: (\S*\$\S*)', open(f'{LOGS}/modifiers.log', encoding='utf-8', errors='ignore').read(), re.M):
    templates.append(re.compile('^' + re.sub(r'\\\$[A-Z_]+\\\$', r'\\w+', re.escape(t)) + '$'))

files = [f for f in glob.glob(ROOT + '/common/**/*.txt', recursive=True) + glob.glob(ROOT + '/events/**/*.txt', recursive=True)]
defined = set()
for f in files:
    t = read(f)
    for k, s, e in blocks(t):
        defined.add(k)
        b = t[s:e]
        i = b.find('{')
        if i > 0:
            for k2, _, _ in blocks(b[i + 1:-1]):
                defined.add(k2)
for f in glob.glob(ROOT + '/localization/**/*.yml', recursive=True):
    for m in re.findall(r'^\s*([\w\.\-]+):\d?\s', open(f, encoding='utf-8-sig', errors='ignore').read(), re.M):
        defined.add(m)

keyre = re.compile(r'^[ \t]*([A-Za-z_][\w\.:]*)\s*(?:=|<|>|\?=)', re.M)
use = collections.Counter(); where = collections.defaultdict(collections.Counter)
for f in files:
    rel = os.path.relpath(f, ROOT).replace('\\', '/')
    t = re.sub(r'#[^\n]*', '', read(f))
    for m in keyre.finditer(t):
        k = m.group(1)
        if ':' in k or k.startswith('@'): continue
        last = k.split('.')[-1]
        if last in V or last in engine or last in defined: continue
        if any(tp.match(last) for tp in templates): continue
        if re.fullmatch(r'\d+', last): continue
        use[last] += 1; where[last][rel.split('/')[0] + '/' + rel.split('/')[1]] += 1
json.dump({k: dict(where[k]) for k in use}, open(os.path.join(os.path.dirname(__file__), 'lint_unknown.json'), 'w'))
for k, n in use.most_common(80):
    print(f'{n:5d} {k:45s} {dict(where[k].most_common(3))}')
print('unbekannte Schluessel gesamt:', len(use), 'Vorkommen:', sum(use.values()))
