"""Compact overview of a CK3 error.log.

Groups every error by message pattern and source file, merges the multi-line
"Script system error!" blocks, separates known harmless load-time noise, and
writes a Markdown report (largest groups first).

python tools/roa_port/log_report.py [error.log] [report.md]
Defaults: C:/Users/Stefan/Desktop/logs 1.21/error.log -> tools/roa_port/data/log_report.md
"""
import os, re, sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = sys.argv[1] if len(sys.argv) > 1 else 'C:/Users/Stefan/Desktop/logs 1.21/error.log'
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'data', 'log_report.md')

# Known noise: harmless, load-time only, or not fixable in the mod (see PORT_1.21.md)
NOISE = [
    ('Provinces without pixels (ROAR map; definition.csv must stay contiguous)', r'has no pixels in provinces'),
    ('Provinces without visual region', r'has no visual geographical region'),
    ('Unused modifier/variable/flag warnings', r'was not used by the script|is set but is never used|is used but is never set'),
    ('Coat of arms generation hints', r'to generate a Coat of Arms|had no founder for coat of arms'),
    ('Vanilla Europe history vs. older ROAR titles (left to ROAR team)', r'Title does not exist: '),
    ('Holes in ROAR title history', r'Hole in history discovered'),
]
WORD_NUM = re.compile(r'\d+')

def norm(s):
    s = re.sub(r"'[^']*'", "'X'", s)
    s = re.sub(r'"[^"]*"', '"X"', s)
    s = re.sub(r'\(Internal ID[^)]*\)', '(ID)', s)
    s = re.sub(r'\[args#\d+\]|\[hash#\d+\]', '', s)
    return WORD_NUM.sub('#', s)[:160]

lines = open(LOG, encoding='utf-8', errors='replace').read().split('\n')
script, other, noise = Counter(), Counter(), Counter()
example = {}
total = 0
i = 0
while i < len(lines):
    l = lines[i]
    m = re.match(r'\[[\d:]+\]\[\w\]\[([^\]]*)\]:\s*(.*)', l)
    if not m:
        i += 1; continue
    total += 1
    msg = m.group(2)
    if msg.startswith('Script system error'):
        err = lines[i + 1].strip() if i + 1 < len(lines) else ''
        loc = lines[i + 2].strip() if i + 2 < len(lines) else ''
        lm = re.search(r'file: (\S+) line: \d+ \(([^)\[]*)', loc)
        where = '%s (%s)' % (lm.group(1), lm.group(2)) if lm else loc.replace('Script location: ', '')
        key = (norm(err.replace('Error: ', '')), where)
        script[key] += 1; example.setdefault(key, err)
        i += 3; continue
    for name, pat in NOISE:
        if re.search(pat, msg):
            noise[name] += 1; break
    else:
        fm = re.search(r'(?:file: |in file: "?|file )([\w/\.\-&]+\.(?:txt|yml|gui|csv))', msg)
        key = (norm(msg), fm.group(1) if fm else m.group(1))
        other[key] += 1; example.setdefault(key, msg)
    i += 1

def table(counter, title, limit):
    out = ['## %s (%d lines, %d groups)\n' % (title, sum(counter.values()), len(counter)),
           '| Count | Message | Where |', '|---:|---|---|']
    for (msg, where), n in counter.most_common(limit):
        ex = example.get((msg, where), msg).replace('|', '/')[:180]
        out.append('| %d | %s | %s |' % (n, ex, where.replace('|', '/')))
    return '\n'.join(out) + '\n'

rep = ['# error.log report', '', 'Source: `%s`  ' % LOG, 'Logged errors: %d' % total, '']
rep.append(table(script, 'Script errors', 150))
rep.append(table(other, 'Other errors', 150))
rep.append('## Known noise (hidden above)\n')
rep += ['- %d x %s' % (n, name) for name, n in noise.most_common()]
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write('\n'.join(rep) + '\n')
print('errors %d | script groups %d (%d lines) | other groups %d (%d lines) | noise %d -> %s' % (
    total, len(script), sum(script.values()), len(other), sum(other.values()), sum(noise.values()), OUT))
