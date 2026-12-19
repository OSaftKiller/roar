"""Rebuild mod overrides of vanilla traditions on top of the vanilla 1.21 definitions.
Keeps the mod's exclusions against mod-only traditions (has_cultural_tradition = <mod tradition>)
by adding them to the vanilla can_pick. Usage: python rebase_traditions.py <mod file> [<mod file> ...]"""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdxblocks import read, blocks

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
VAN = r'C:/Program Files (x86)/Steam/steamapps/common/Crusader Kings III/game/common/culture/traditions'

vdef = {}
for f in glob.glob(VAN + '/*.txt'):
    t = read(f)
    for k, s, e in blocks(t):
        vdef[k] = t[s:e]

def add_exclusions(block, excl, src):
    lines = ''.join(f'\t\t\thas_cultural_tradition = {x}\n' for x in excl)
    ins = f'\n\t\t# roa: exclusions with mod traditions (from {src})\n\t\tNOR = {{\n{lines}\t\t}}'
    m = re.search(r'\n\tcan_pick\s*=\s*\{', block)
    if m:
        return block[:m.end()] + ins + block[m.end():]
    i = block.rfind('}')
    return block[:i] + f'\n\tcan_pick = {{{ins}\n\t}}\n' + block[i:]

for path in sys.argv[1:]:
    src = os.path.basename(path)
    t = read(path)
    out, log = [], []
    for k, s, e in blocks(t):
        mb = t[s:e]
        if k.startswith('@') or k not in vdef:
            out.append(mb); log.append(f'{k}: kept (mod-only)'); continue
        excl = sorted({x for x in re.findall(r'has_cultural_tradition\s*=\s*(\w+)', re.sub(r'#[^\n]*', '', mb)) if x not in vdef})
        nb = vdef[k]
        if excl:
            nb = add_exclusions(nb, excl, src)
        out.append(nb)
        log.append(f'{k}: vanilla 1.21' + (f' + exclusions {excl}' if excl else ''))
    hdr = ('# roa 1.21: vanilla 1.21 traditions; the mod only adds exclusions against its own traditions (marked # roa).\n'
           '# The previous versions were 1.17/1.18 copies with parameters of the removed building system.\n\n')
    open(path, 'w', encoding='utf-8-sig', newline='\n').write(hdr + '\n\n'.join(out) + '\n')
    print(src); print('  ' + '\n  '.join(log))
