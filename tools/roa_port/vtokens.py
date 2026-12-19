import os,re,pickle,sys
root=sys.argv[1]; out=sys.argv[2]
tok=re.compile(r'[A-Za-z_][A-Za-z0-9_]{2,}')
s=set()
for d in ['common','events','history','gfx','gui','map_data']:
    for dp,dn,fn in os.walk(os.path.join(root,d)):
        for f in fn:
            if f.endswith(('.txt','.gui','.csv','.map','.settings','.asset')):
                try: s.update(tok.findall(open(os.path.join(dp,f),encoding='utf-8',errors='ignore').read()))
                except Exception as e: pass
pickle.dump(s,open(out,'wb')); print(len(s))
