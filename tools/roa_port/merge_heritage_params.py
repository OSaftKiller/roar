"""Add 1.21 vanilla heritage parameters (trade-good demands etc.) to the
mod's overriding 00_heritage.txt. ROAR's file is from 1.18 and lacks them, so
buildings report 'Invalid culture parameter'. Only missing `x = yes` lines
are added; ROAR's own parameters stay untouched."""
import re, sys
sys.path.insert(0, 'tools/roa_port')
from pdxblocks import read, blocks

V = 'C:/Program Files (x86)/Steam/steamapps/common/Crusader Kings III/game/common/culture/pillars/00_heritage.txt'
M = 'common/culture/pillars/00_heritage.txt'

def params(body):
    m = re.search(r'\n(\t)parameters\s*=\s*\{([^{}]*)\}', body)
    return m, (re.findall(r'^\s*(\w+)\s*=\s*yes', re.sub(r'#[^\n]*', '', m.group(2)), re.M) if m else [])

vt = read(V); mt = read(M)
vb = {k: vt[s:e] for k, s, e in blocks(vt)}
out, pos, added, blocks_touched = [], 0, 0, 0
for k, s, e in blocks(mt):
    if k not in vb:
        continue
    body = mt[s:e]
    _, vp = params(vb[k])
    m, mp = params(body)
    miss = [p for p in vp if p not in mp]
    if not miss:
        continue
    lines = ''.join('\t\t%s = yes # roa 1.21\n' % p for p in miss)
    if m:
        close = m.end() - 1          # position of '}' of parameters block
        line_start = body.rfind('\n', 0, close) + 1
        body = body[:line_start] + lines + body[line_start:]
    else:
        last = body.rfind('}')
        body = body[:last] + '\tparameters = { # roa 1.21\n' + lines + '\t}\n' + body[last:]
    out.append(mt[pos:s]); out.append(body); pos = e
    added += len(miss); blocks_touched += 1
out.append(mt[pos:])
open(M, 'w', encoding='utf-8-sig', newline='\n').write(''.join(out))
print('heritages', blocks_touched, 'params added', added)
