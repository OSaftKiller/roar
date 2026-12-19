import sys,re
bad=0
for p in sys.argv[1:]:
    t=open(p,encoding='utf-8-sig',errors='replace').read()
    t=re.sub(r'"[^"\n]*"','""',t); t=re.sub(r'#[^\n]*','',t)
    d=0; neg=False
    for ch in t:
        if ch=='{': d+=1
        elif ch=='}':
            d-=1
            if d<0: neg=True
    if d!=0 or neg: bad+=1; print('UNBALANCED',d,'neg' if neg else '',p)
print('geprueft',len(sys.argv)-1,'fehlerhaft',bad)
