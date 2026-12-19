"""Convert mod-only doctrines/tenets/doctrine groups from the 1.17 format
(common/religion/doctrines: group blocks containing doctrines) to 1.21
(tenet_types, doctrine_group_types, doctrine_types)."""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from pdxblocks import read, blocks

MOD = r'C:/Users/Stefan/Documents/Paradox Interactive/Crusader Kings III/mod/roa/common/religion'
VAN = r'C:/Program Files (x86)/Steam/steamapps/common/Crusader Kings III/game/common/religion'

def keys(folder):
    s = set()
    for f in glob.glob(f'{VAN}/{folder}/*.txt'):
        s.update(k for k, _, _ in blocks(read(f)))
    return s

vd, vt, vg = keys('doctrine_types'), keys('tenet_types'), keys('doctrine_group_types')
GROUP_FIELDS = {'group', 'number_of_picks', 'is_available_on_create', 'name', 'can_change', 'visible'}

def inner(b):
    return b[b.find('{') + 1:b.rfind('}')]

def sub_block(body, key):
    for k, s, e in blocks(body):
        if k == key:
            return s, e
    return None

# collect all mod tenet keys (for has_doctrine -> has_tenet decisions)
all_tenets = set(vt)
for f in glob.glob(f'{MOD}/doctrines/*.txt'):
    t = read(f)
    for g, s, e in blocks(t):
        b = t[s:e]
        if re.search(r'group\s*=\s*"?core_tenets"?', b):
            all_tenets.update(k for k, _, _ in blocks(inner(b)) if k not in GROUP_FIELDS)

def fix_rite_scope(txt):
    # piety_cost root is a Rite in 1.21
    def r(m):
        key = m.group(1)
        return ('rite_has_tenet = ' if key in all_tenets else 'rite_has_doctrine = ') + key
    return re.sub(r'\bhas_doctrine\s*=\s*(\w+)', r, txt)

def fix_faith_scope(txt):
    txt = re.sub(r'\bhas_doctrine\s*=\s*(tenet_\w+)', r'has_tenet = \1', txt)
    txt = re.sub(r'\bdoctrine:(tenet_\w+)', r'tenet:\1', txt)
    # religion_tag still exists in 1.21 (used in vanilla tenets); leave as is
    return txt

LEVELS = {'0': 'righteous', '1': 'astray', '2': 'hostile', '3': 'evil'}

def convert_entry(key, body, extra_lines):
    i = body.find('{')
    head, rest = body[:i + 1], body[i + 1:]
    pc = sub_block(rest, 'piety_cost')
    if pc:
        s, e = pc
        rest = rest[:s] + fix_rite_scope(rest[s:e]) + rest[e:]
    rest = fix_faith_scope(rest)
    # 1.17 hostility parameters -> 1.21 special_parameters
    hl, same = [], None
    pb = sub_block(rest, 'parameters')
    if pb:
        s, e = pb
        blk = rest[s:e]
        for m in re.finditer(r'hostility_override_(\w+)\s*=\s*(\d)', blk):
            hl.append((m.group(1), LEVELS.get(m.group(2), 'astray')))
        m = re.search(r'same_hof_hostility_override\s*=\s*(\d)', blk)
        if m: same = LEVELS.get(m.group(1), 'righteous')
        blk = re.sub(r'[ \t]*(hostility_override_\w+|same_hof_hostility_override)\s*=\s*\d[ \t]*\r?\n?', '', blk)
        if not re.search(r'\w', blk[blk.find('{') + 1:blk.rfind('}')]):
            blk = ''
        rest = rest[:s] + blk + rest[e:]
    if hl or same:
        sp = '\n\tspecial_parameters = { # roa: converted from 1.17 hostility_override parameters\n'
        if hl:
            sp += '\t\thostility_level_override = {\n' + ''.join(f'\t\t\t{k} = {v}\n' for k, v in hl) + '\t\t}\n'
        if same:
            sp += f'\t\tsame_hof_hostility_override = {same}\n'
        sp += '\t}\n'
        rest = rest[:rest.rfind('}')] + sp + rest[rest.rfind('}'):]
    ins = ''.join(f'\n\t{l}' for l in extra_lines)
    return head + ins + '\n' + rest

out_t, out_d, out_g = [], [], []
log = []
for f in sorted(glob.glob(f'{MOD}/doctrines/*.txt')):
    t = read(f)
    src = os.path.basename(f)
    for g, s, e in blocks(t):
        gb = t[s:e]
        gi = inner(gb)
        m = re.search(r'^\s*group\s*=\s*"?(\w+)"?', gi, re.M)
        category = m.group(1) if m else 'special'
        entries = [(k, gi[s2:e2]) for k, s2, e2 in blocks(gi) if k not in GROUP_FIELDS]
        new = [(k, b) for k, b in entries if k not in vd and k not in vt]
        if not new:
            continue
        if category == 'core_tenets':
            for k, b in new:
                out_t.append(f'# roa: from {src}\n' + convert_entry(k, b, []))
                log.append(f'tenet    {k}')
            continue
        if g not in vg:
            out_g.append(f'{g} = {{ # roa: from {src}\n\tcategory = {category}\n}}')
            log.append(f'group    {g} ({category})')
        for idx, (k, b) in enumerate(entries):
            if k in vd or k in vt:
                continue
            out_d.append(f'# roa: from {src}\n' + convert_entry(k, b, [f'doctrine_group_type = {g}', f'index = {idx}']))
            log.append(f'doctrine {k} -> {g}')

def write(path, parts, title):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    hdr = f'# roa 1.21: {title}\n# Converted from the 1.17 doctrine format (common/religion/doctrines).\n\n'
    open(path, 'w', encoding='utf-8-sig', newline='\n').write(hdr + '\n\n'.join(parts) + '\n')

write(f'{MOD}/tenet_types/zz_roa_tenet_types.txt', out_t, 'mod-only tenets')
write(f'{MOD}/doctrine_group_types/zz_roa_doctrine_group_types.txt', out_g, 'mod-only doctrine groups')
write(f'{MOD}/doctrine_types/zz_roa_doctrine_types.txt', out_d, 'mod-only doctrines')
print('\n'.join(log))
print(len(out_t), 'tenets,', len(out_g), 'groups,', len(out_d), 'doctrines')
