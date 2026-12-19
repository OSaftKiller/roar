"""Parse top-level blocks of Paradox script files and compare mod vs vanilla.

Usage:
  python pdxblocks.py report <modfile> <vanillafile>
"""
import re, sys

def read(p):
    with open(p, encoding='utf-8-sig', errors='replace') as f:
        return f.read().replace('\r\n', '\n')

def blocks(text):
    """Return list of (key, start, end) for top-level `key = {...}` or `key = value` entries.
    start..end covers the full text of the entry (without leading comments)."""
    out = []
    i, n = 0, len(text)
    depth = 0
    cur = None
    while i < n:
        c = text[i]
        if c == '#':
            j = text.find('\n', i)
            i = n if j < 0 else j
            continue
        if c == '"':
            j = i + 1
            while j < n and text[j] != '"':
                if text[j] == '\\': j += 1
                j += 1
            i = j + 1
            continue
        if depth == 0 and cur is None:
            m = re.match(r'(@?[A-Za-z0-9_\.:@\-\[\]]+)\s*(=|\?=)\s*', text[i:])
            if m:
                key = m.group(1)
                j = i + m.end()
                if j < n and text[j] == '{':
                    cur = (key, i)
                    depth = 1
                    i = j + 1
                    continue
                else:
                    m2 = re.match(r'("[^"]*"|[^\s#{}]+)', text[j:])
                    e = j + (m2.end() if m2 else 0)
                    out.append((key, i, e))
                    i = e
                    continue
        if c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0 and cur is not None:
                out.append((cur[0], cur[1], i + 1))
                cur = None
        i += 1
    return out

def norm(s):
    s = re.sub(r'#[^\n]*', '', s)
    return re.sub(r'\s+', ' ', s).strip()

def blockmap(text):
    d = {}
    order = []
    for k, s, e in blocks(text):
        if k not in d:
            order.append(k)
        d[k] = text[s:e]
    return d, order

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'report':
        mt, vt = read(sys.argv[2]), read(sys.argv[3])
        md, mo = blockmap(mt)
        vd, vo = blockmap(vt)
        only_m = [k for k in mo if k not in vd]
        only_v = [k for k in vo if k not in md]
        diff = [k for k in mo if k in vd and norm(md[k]) != norm(vd[k])]
        same = [k for k in mo if k in vd and norm(md[k]) == norm(vd[k])]
        print(f'mod={len(mo)} van={len(vo)} same={len(same)} diff={len(diff)} only_mod={len(only_m)} only_van={len(only_v)}')
        print('ONLY_MOD:', ' '.join(only_m))
        print('DIFF:', ' '.join(diff))
