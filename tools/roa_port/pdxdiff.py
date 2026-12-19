import sys,os,difflib
sys.path.insert(0,os.path.dirname(__file__))
from pdxblocks import read,blocks
mf,vf=sys.argv[1],sys.argv[2]; keys=sys.argv[3].split(',')
mt,vt=read(mf),read(vf)
mb={k:mt[s:e] for k,s,e in blocks(mt)}; vb={k:vt[s:e] for k,s,e in blocks(vt)}
for k in keys:
    a=[l.strip() for l in vb.get(k,'').split('\n') if l.strip()]
    b=[l.strip() for l in mb.get(k,'').split('\n') if l.strip()]
    print(f'######## {k}')
    for l in difflib.unified_diff(a,b,'vanilla','mod',n=1,lineterm=''):
        if l.startswith(('---','+++')): continue
        print(l)
