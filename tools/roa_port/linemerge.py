"""Zeilenweiser selektiver Merge: Basis Vanilla, Mod-Hunks nur wenn sie KEEP-Tokens enthalten.
python linemerge.py mod vanilla out token1,token2,...  (Token = Regex)"""
import sys,re,difflib,os
sys.path.insert(0,os.path.dirname(__file__))
from pdxblocks import read
mf,vf,of,keys=sys.argv[1:5]
pat=re.compile('|'.join(keys.split(',')))
mt,vt=read(mf),read(vf)
ml=mt.split('\n'); vl=vt.split('\n')
sm=difflib.SequenceMatcher(None,[l.strip() for l in vl],[l.strip() for l in ml],autojunk=False)
out=[]
for op,a1,a2,b1,b2 in sm.get_opcodes():
    if op=='equal' or op=='delete': out+=vl[a1:a2]; continue
    seg=ml[b1:b2]
    if any(pat.search(l.split('#')[0]) for l in seg):
        print(f'MOD-HUNK {op} van {a1+1}-{a2} -> mod {b1+1}-{b2}: {seg[0].strip()[:60]!r} .. ({b2-b1} Zeilen, ersetzt {a2-a1})')
        out+=seg
    else:
        out+=vl[a1:a2]
open(of,'w',encoding='utf-8-sig',newline='\r\n').write('\n'.join(out))
