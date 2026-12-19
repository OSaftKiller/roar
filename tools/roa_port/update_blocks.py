"""Update stale vanilla copies inside a mod override without changing which entries exist.
For every top-level block of the mod file that also exists in the vanilla file:
  identical                      -> unchanged
  differs, no mod-only tokens    -> replaced by the vanilla 1.21 block (stale copy of an older vanilla version)
  differs, contains mod tokens   -> kept (mod customisation)
Blocks only in the mod stay; blocks only in vanilla are NOT added (the mod may have removed them on purpose).
Usage: python update_blocks.py <mod file> <vanilla file> [--apply]"""
import os, re, sys, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdxblocks import read, blocks, norm

HERE = os.path.dirname(os.path.abspath(__file__))
V = pickle.load(open(os.path.join(HERE, 'data', 'vtokens.pkl'), 'rb'))
tok = re.compile(r'[A-Za-z_][A-Za-z0-9_]{2,}')

def mod_tokens(s):
    return {t for t in tok.findall(re.sub(r'#[^\n]*', '', s)) if t not in V}

def update(mod_path, van_path, apply=False):
    mt, vt = read(mod_path), read(van_path)
    vb = {k: vt[s:e] for k, s, e in blocks(vt)}
    out = mt; changed = []
    for k, s, e in reversed(blocks(mt)):
        if k not in vb or k.startswith('@'): continue
        mb = mt[s:e]
        if norm(mb) == norm(vb[k]) or mod_tokens(mb): continue
        out = out[:s] + vb[k] + out[e:]
        changed.append(k)
    if changed and apply:
        if 'roa 1.21' not in out[:300]:
            out = '# roa 1.21: stale vanilla copies in this override updated to vanilla 1.21 (mod entries unchanged).\n' + out.lstrip('﻿')
        open(mod_path, 'w', encoding='utf-8-sig', newline='\n').write(out)
    return list(reversed(changed))

if __name__ == '__main__':
    ch = update(sys.argv[1], sys.argv[2], '--apply' in sys.argv)
    print(f'{len(ch)} updated: {" ".join(ch[:10])}{" ..." if len(ch) > 10 else ""}')
