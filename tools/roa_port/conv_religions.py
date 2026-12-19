import os
"""Convert 1.17 religions/faiths/holy sites of the mod to the 1.21 layout."""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from pdxblocks import read, blocks

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
MOD = ROOT + '/common/religion'
VAN = r'C:/Program Files (x86)/Steam/steamapps/common/Crusader Kings III/game/common/religion'

DISABLE = ['aluk_religion', 'biliku_religion', 'dab_qhuas_religion', 'dayawism_religion', 'hantuism_religion',
           'kamuyism_religion', 'muism_religion', 'satsana_phi_religion', 'shamanism_religion',
           'shintoism_religion', 'tolotang_religion', 'utaki_religion']
REL_DETAILS = {'family', 'graphical_faith', 'piety_icon_group', 'doctrine_background_icon', 'theocracy_government_type'}
FAITH_DETAILS = {'color', 'icon', 'reformed_icon', 'religious_head', 'graphical_faith', 'head_of_rite'}

def inner(b): return b[b.find('{') + 1:b.rfind('}')]
def entries(text): return [(k, text[s:e]) for k, s, e in blocks(text)]
def val(entry): return entry.split('=', 1)[1].strip()

# ---------- reference data ----------
titles = set()
for f in glob.glob(ROOT + '/common/landed_titles/*.txt'):
    titles.update(re.findall(r'\b([ekdcb]_[A-Za-z0-9_\-]+)\s*=\s*\{', read(f)))
tenet_keys = set()
for f in glob.glob(VAN + '/tenet_types/*.txt') + glob.glob(MOD + '/tenet_types/*.txt'):
    tenet_keys.update(k for k, _, _ in blocks(read(f)))
doctrine_keys = set()
for f in glob.glob(VAN + '/doctrine_types/*.txt') + glob.glob(MOD + '/doctrine_types/*.txt'):
    doctrine_keys.update(k for k, _, _ in blocks(read(f)))

vrel_file = {}
for f in glob.glob(VAN + '/religion_types/*.txt'):
    for k, _, _ in blocks(read(f)):
        vrel_file[k] = os.path.basename(f)
vfaith_text = read(VAN + '/faith_types/00_faith_types.txt')
vfaiths = [(k, vfaith_text[s:e]) for k, s, e in blocks(vfaith_text)]
vfaith_rel = {k: re.search(r'religion\s*=\s*(\w+)', b).group(1) for k, b in vfaiths}

# ---------- holy sites ----------
mod_hs, hs_log = {}, []
for f in sorted(glob.glob(MOD + '/holy_sites/*.txt')):
    for k, b in entries(read(f)):
        if k.startswith('@'): continue
        mod_hs[k] = b
vhs_text = read(VAN + '/holy_site_types/00_holy_site_types.txt')
vhs = [(k, vhs_text[s:e]) for k, s, e in blocks(vhs_text)]

def conv_holy_site(k, b):
    out = [f'{k} = {{']
    params, cmod = [], None
    for kk, e in entries(inner(b)):
        if kk in ('county', 'barony'):
            out.append(f'\t{kk} = {val(e)}')
        elif kk == 'flag':
            params.append(val(e))
        elif kk == 'character_modifier':
            cmod = inner(e)
        elif kk == 'parameters':
            params += [p.split('=')[0].strip() for p in inner(e).split('\n') if p.strip() and not p.strip().startswith('#')]
        else:
            out.append('\t' + e.strip())
    if params:
        out.append('\tparameters = {\n' + ''.join(f'\t\t{p}\n' for p in params) + '\t}')
    if cmod is not None:
        cm = re.sub(r'^\s*name\s*=\s*\S+\s*$', '', cmod, flags=re.M)  # 'name' not valid inside modifiers here
        cm = cm.replace('development_growth_factor', 'prosperity_growth_factor')
        out.append('\t# roa: 1.17 character_modifier, applies when this is an eminent holy site of the faith')
        out.append('\tfaith_character_modifier = {' + cm.rstrip() + '\n\t}')
    out.append('}')
    return '\n'.join(out)

valid_hs = set()
out_hs = []
for k, b in mod_hs.items():
    c = re.search(r'county\s*=\s*([\w\-]+)', b)
    if c and c.group(1) not in titles:
        hs_log.append(f'holy site {k}: county {c.group(1)} missing in mod - skipped'); continue
    out_hs.append(conv_holy_site(k, b)); valid_hs.add(k)
kept_vhs = []
for k, b in vhs:
    if k in mod_hs: continue
    c = re.search(r'county\s*=\s*([\w\-]+)', b)
    if (c and c.group(1) in titles) or re.search(r'is_dynamic\s*=\s*yes', b):
        kept_vhs.append(b); valid_hs.add(k)
for f in glob.glob(VAN + '/holy_site_types/01_*.txt'):
    valid_hs.update(k for k, _, _ in blocks(read(f)))

# ---------- religions / faiths ----------
mod_rel = {}      # key -> (file, body)
for f in sorted(glob.glob(MOD + '/religions/*.txt')):
    for k, b in entries(read(f)):
        mod_rel[k] = (os.path.basename(f), b)

unknown = set()
def split_doctrines(lines, where):
    ten, doc = [], []
    for d in lines:
        if d in tenet_keys: ten.append(d)
        elif d in doctrine_keys: doc.append(d)
        else: unknown.add(d); hs_log.append(f'{where}: unknown doctrine/tenet {d} dropped')
    return ten, doc

def hs_lists(sites, n_eminent):
    sites = [s for s in sites if s in valid_hs]
    return sites[:n_eminent], sites[n_eminent:]

def conv_faith(fk, fb, religion, n_eminent):
    details, sites, docs, other = [], [], [], []
    for kk, e in entries(inner(fb)):
        if kk in FAITH_DETAILS: details.append(e.strip())
        elif kk == 'holy_site': sites.append(val(e))
        elif kk == 'doctrine': docs.append(val(e))
        elif kk == 'doctrine_selection_pair':
            e2 = re.sub(r'\bfallback_doctrine\b', 'fallback_tenet', e)
            e2 = re.sub(r'\bdoctrine\s*=', 'tenet =', e2)
            other.append(e2.replace('doctrine_selection_pair', 'tenet_selection_pair', 1).strip())
        else: other.append(e.strip())
    ten, doc = split_doctrines(docs, f'faith {fk}')
    em, reg = hs_lists(sites, n_eminent)
    o = [f'{fk} = {{', '\tfaith_details = {', f'\t\treligion = {religion}'] + [f'\t\t{d}' for d in details] + ['\t}']
    if em: o.append('\teminent_holy_sites = { ' + ' '.join(em) + ' }')
    if reg: o.append('\tholy_sites = { ' + ' '.join(reg) + ' }')
    if ten: o.append('\ttenets = {\n' + ''.join(f'\t\t{t}\n' for t in ten) + '\t}')
    if doc: o.append('\tdoctrines = {\n' + ''.join(f'\t\t{d}\n' for d in doc) + '\t}')
    o += ['\t' + x.replace('\n', '\n') for x in other]
    o.append('}')
    return '\n'.join(o), sites

def conv_religion(rk, rb):
    details, docs, other, faiths = [], [], [], []
    for kk, e in entries(inner(rb)):
        if kk in REL_DETAILS:
            details.append(e.strip().replace('doctrine_background_icon', 'tenet_background_icon', 1))
        elif kk == 'doctrine': docs.append(val(e))
        elif kk == 'faiths': faiths = entries(inner(e))
        else: other.append(e.strip())
    ten, doc = split_doctrines(docs, f'religion {rk}')
    o = [f'{rk} = {{', '\treligion_details = {'] + [f'\t\t{d}' for d in details] + ['\t}',
         '\teminent_holy_sites_max = 5 # roa: every 1.17 holy site granted its bonus']
    o += [f'\tdoctrine = {d}' for d in doc]
    if ten: hs_log.append(f'religion {rk}: tenets on religion level ignored: {ten}')
    o += ['\t' + x for x in other]
    o.append('}')
    return '\n'.join(o), faiths

out_rel, out_faith, faith_override_sites = [], [], {}
mod_faith_rel = {}
for rk, (src, rb) in mod_rel.items():
    rtext, faiths = conv_religion(rk, rb)
    vanilla_rel = rk in vrel_file
    if not vanilla_rel:
        out_rel.append(f'# roa: from religions/{src}\n' + rtext)
    for fk, fb in faiths:
        mod_faith_rel[fk] = rk
        if fk in vfaith_rel and vfaith_rel[fk] == rk:
            # same faith in vanilla: keep vanilla definition, only take the mod holy sites
            faith_override_sites[fk] = [val(e) for kk, e in entries(inner(fb)) if kk == 'holy_site']
            continue
        ftext, _ = conv_faith(fk, fb, rk, 5 if not vanilla_rel else 3)
        out_faith.append(f'# roa: from religions/{src}\n' + ftext)

# vanilla faith file override
vout = []
for k, b in vfaiths:
    r = vfaith_rel[k]
    if r in DISABLE and k not in mod_faith_rel: continue
    if k in mod_faith_rel and mod_faith_rel[k] != r: continue  # redefined by the mod under its own religion
    if k in faith_override_sites:
        em, reg = hs_lists(faith_override_sites[k], 3)
        b = re.sub(r'\n\s*eminent_holy_sites\s*=\s*\{[^}]*\}', '', b)
        b = re.sub(r'\n\s*holy_sites\s*=\s*\{[^}]*\}', '', b)
        ins = '\n\t# roa: holy sites from the mod (mod map)'
        if em: ins += '\n\teminent_holy_sites = { ' + ' '.join(em) + ' }'
        if reg: ins += '\n\tholy_sites = { ' + ' '.join(reg) + ' }'
        i = b.find('{'); b = b[:i + 1] + ins + b[i + 1:]
    else:
        def filt(m):
            items = [x for x in m.group(2).split() if x in valid_hs]
            return f'{m.group(1)}{{ {" ".join(items)} }}' if items else ''
        b = re.sub(r'((?:eminent_)?holy_sites\s*=\s*)\{([^}]*)\}', filt, b)
    vout.append(b)

def write(rel, parts, title):
    p = f'{MOD}/{rel}'; os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8-sig', newline='\n').write(f'# roa 1.21: {title}\n\n' + '\n\n'.join(parts) + '\n')

write('religion_types/zz_roa_religion_types.txt', out_rel, 'mod-only religions, converted from the 1.17 format (common/religion/religions)')
write('faith_types/zz_roa_faith_types.txt', out_faith, 'mod faiths, converted from the 1.17 format (common/religion/religions)')
write('faith_types/00_faith_types.txt', vout, 'vanilla 1.21 faiths, overridden: disabled Asian vanilla religions removed, holy sites from the mod map, holy sites missing on the mod map removed')
write('holy_site_types/00_holy_site_types.txt', kept_vhs, 'vanilla 1.21 holy sites whose county exists on the mod map')
write('holy_site_types/zz_roa_holy_site_types.txt', out_hs, 'mod holy sites, converted from the 1.17 format (common/religion/holy_sites)')
for r in DISABLE:
    write('religion_types/' + vrel_file[r], [], f'intentionally empty - {r} is covered by the mod\'s own religions')
open(os.path.join(os.path.dirname(__file__), 'religion_log.txt'), 'w').write('\n'.join(hs_log))
print(f'religions {len(out_rel)}, mod faiths {len(out_faith)}, vanilla faiths kept {len(vout)} (mod holy sites on {len(faith_override_sites)}),'
      f' holy sites mod {len(out_hs)} vanilla kept {len(kept_vhs)}, disabled religions {len(DISABLE)}')
print('unknown doctrines/tenets:', sorted(unknown))
