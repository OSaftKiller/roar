"""Merge an outdated mod override onto the current vanilla file.
python pdxmerge.py <modfile> <vanillafile> <outfile> [--keep KEY,KEY] [--vanilla KEY,KEY]
Rules per top-level block:
  only vanilla           -> vanilla
  same                   -> vanilla
  differs, mod block uses identifiers unknown to vanilla -> MOD (mod customisation)
  differs otherwise      -> VANILLA (vanilla changed since mod's base)
  only mod               -> appended (mod addition)
--keep / --vanilla override the decision for specific keys.
"""
import sys,re,pickle,os
sys.path.insert(0,os.path.dirname(__file__))
from pdxblocks import read,blocks,norm
V=pickle.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'data','vtokens.pkl'),'rb'))
tok=re.compile(r'[A-Za-z_][A-Za-z0-9_]{2,}')
def strip_comments(s): return re.sub(r'#[^\n]*','',s)
def modtokens(s): return sorted({t for t in tok.findall(strip_comments(s)) if t not in V})
args=sys.argv[1:]
keep=set(); van=set()
if '--keep' in args: i=args.index('--keep'); keep=set(args[i+1].split(',')); del args[i:i+2]
if '--vanilla' in args: i=args.index('--vanilla'); van=set(args[i+1].split(',')); del args[i:i+2]
mf,vf,of=args
mt,vt=read(mf),read(vf)
mb={k:mt[s:e] for k,s,e in blocks(mt)}
morder=[k for k,_,_ in blocks(mt)]
vbl=blocks(vt)
vkeys={k for k,_,_ in vbl}
out=[];pos=0;log=[]
for k,s,e in vbl:
    out.append(vt[pos:s]); pos=e
    body=vt[s:e]
    if k in mb and norm(mb[k])!=norm(body):
        mtoks=modtokens(mb[k])
        if (k in keep) if '_ALL_' in van else ((mtoks or k in keep) and k not in van):
            out.append(mb[k])
            vnew=sorted(set(tok.findall(strip_comments(body)))-set(tok.findall(strip_comments(mb[k]))))
            tag='KONFLIKT' if vnew else 'MOD     '
            log.append(f'{tag} {k}  [{" ".join(mtoks[:6])}]' + (f'  vanilla-neu: {" ".join(vnew[:8])}' if vnew else ''))
            continue
        log.append(f'VANILLA {k}')
    out.append(body)
out.append(vt[pos:])
add=[k for k in dict.fromkeys(morder) if k not in vkeys]
if add:
    out.append('\n\n###############################################################\n# roa: mod-specific entries (carried over from the old mod version)\n###############################################################\n\n')
    for k in add:
        out.append(mb[k]+'\n\n'); log.append(f'ADDED   {k}  [{" ".join(modtokens(mb[k])[:6])}]')
res=''.join(out).replace('\r\n','\n')
open(of,'w',encoding='utf-8-sig',newline='\r\n').write(res)
print('\n'.join(log))
