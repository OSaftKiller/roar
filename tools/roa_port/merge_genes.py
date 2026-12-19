"""Merge mod gene override files onto vanilla 1.21 genes.
Levels: root(special_genes) > group(accessory_genes/morph_genes) > gene > template > lists(male/female/boy/girl)."""
import os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from pdxblocks import read, blocks

def inner_span(b):
    return b.find('{') + 1, b.rfind('}')

def children(b):
    s0, e0 = inner_span(b)
    body = b[s0:e0]
    return [(k, body[s:e]) for k, s, e in blocks(body)]

def list_items(b):
    s0, e0 = inner_span(b)
    return re.findall(r'^\s*([\d\.]+)\s*=\s*"?([\w\-]+)"?', b[s0:e0], re.M)

def insert_before_close(b, text):
    e = b.rfind('}')
    return b[:e].rstrip() + '\n' + text + '\n' + b[e:]

log = []
import glob as _g
ACC = set()
for _root in [r'C:/Program Files (x86)/Steam/steamapps/common/Crusader Kings III/game', os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))]:
    for _f in _g.glob(_root + '/gfx/portraits/accessories/**/*.txt', recursive=True):
        ACC.update(k for k, _, _ in blocks(read(_f)))
skipped = []
def merge_template(vt, mt, name):
    out = vt
    for lk, lb in children(mt):
        if lk not in ('male', 'female', 'boy', 'girl'): continue
        mitems = list_items(lb)
        vl = [b for k, b in children(out) if k == lk]
        if not vl:
            out = insert_before_close(out, '\t\t\t\t' + lb.strip() + ' # roa'); log.append(f'{name}.{lk}: list added'); continue
        vnames = {n for _, n in list_items(vl[0])}
        add = [(w, n) for w, n in mitems if n not in vnames and (n in ACC or skipped.append(n))]
        if add:
            newl = insert_before_close(vl[0], ''.join(f'\t\t\t\t\t{w} = {n} # roa\n' for w, n in add).rstrip())
            out = out.replace(vl[0], newl, 1)
            log.append(f'{name}.{lk}: +{len(add)} mod accessories')
    return out

def merge_gene(vg, mg, gname):
    vch = children(vg); mch = children(mg)
    vk = {k for k, _ in vch}
    out = vg
    for k, b in mch:
        if k in vk and '{' in b:
            vb = [x for kk, x in vch if kk == k][0]
            nb = merge_template(vb, b, f'{gname}.{k}')
            out = out.replace(vb, nb, 1)
    idx = [int(x) for x in re.findall(r'^\s*index\s*=\s*(\d+)', out, re.M)]
    nxt = max(idx) + 1 if idx else 0
    for k, b in mch:
        if k not in vk and '{' in b:
            names = [n for _, n in re.findall(r'^\s*([\d\.]+)\s*=\s*"?([\w\-]+)"?', b, re.M)]
            if names and not any(n in ACC for n in names):
                log.append(f'{gname}.{k}: template skipped (no existing accessories)'); continue
            b2 = re.sub(r'(^\s*index\s*=\s*)\d+', lambda m: f'{m.group(1)}{nxt}', b, count=1, flags=re.M)
            nxt += 1
            out = insert_before_close(out, '\t\t\t# roa: mod template\n\t\t\t' + b2.strip())
            log.append(f'{gname}.{k}: mod template added')
    return out

def merge_file(mod_path, van_path, out_path):
    vt, mt = read(van_path), read(mod_path)
    out = vt
    vroot = blocks(vt); mroot = blocks(mt)
    for rk, rs, re_ in mroot:
        mb = mt[rs:re_]
        vr = [vt[s:e] for k, s, e in vroot if k == rk]
        if not vr:
            out += '\n# roa: mod block\n' + mb + '\n'; continue
        vrb = vr[0]; nrb = vrb
        for gk, gb in children(mb):                       # accessory_genes / morph_genes
            vg = [b for k, b in children(nrb) if k == gk]
            if not vg:
                nrb = insert_before_close(nrb, '\t' + gb.strip()); continue
            ng = vg[0]
            vgenes = {k: b for k, b in children(ng)}
            for gene, geneb in children(gb):
                if gene in vgenes:
                    merged = merge_gene(vgenes[gene], geneb, gene)
                    ng = ng.replace(vgenes[gene], merged, 1)
                elif '{' in geneb:
                    ng = insert_before_close(ng, '\t\t# roa: mod gene\n\t\t' + geneb.strip())
                    log.append(f'{gene}: mod gene added')
            nrb = nrb.replace(vg[0], ng, 1)
        out = out.replace(vrb, nrb, 1)
    hdr = '# roa 1.21: merged onto vanilla 1.21.2 genes - mod accessories/templates/genes added (marked # roa).\n'
    open(out_path, 'w', encoding='utf-8-sig', newline='\n').write(hdr + out.lstrip('﻿'))

if __name__ == '__main__':
    merge_file(sys.argv[1], sys.argv[2], sys.argv[3])
    print('\n'.join(log) or 'keine Mod-Ergaenzungen'); print('nicht existierende Accessories uebersprungen:', len(skipped), sorted(set(skipped))[:10])
