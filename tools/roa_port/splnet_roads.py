"""Compare the strips of a .splnet with the road_types definitions.
Strips: section #05f5, first/last anchor = province_id * 100.
python splnet_roads.py <decoded.txt> <road_types dir>"""
import re, sys, glob, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdxblocks import read, blocks
def strips(path):
    """Strips in section #05f5: list of anchors, first/last are hubs (province_id * 100)."""
    s = open(path).read(); i = s.index('#05f5 ='); j = s.index('#05f6 =')
    out = set()
    for m in re.finditer(r'#05f7 = \{ ([u\d ]+) \}', s[i:j]):
        an = [int(x[1:]) for x in m.group(1).split()]
        if an[0] % 100 == 0 and an[-1] % 100 == 0:
            out.add(tuple(sorted((an[0] // 100, an[-1] // 100))))
    return out
def roads(d):
    res = {}
    for f in glob.glob(d + '/*.txt'):
        t = read(f)
        for k, a, b in blocks(t):
            m = re.search(r'provinces\s*=\s*\{([^}]*)\}', t[a:b])
            ps = list(map(int, re.findall(r'\d+', re.sub(r'#[^\n]*', '', m.group(1))))) if m else []
            if len(ps) > 1: res[k] = ps
    return res
if __name__ == '__main__':
    st = strips(sys.argv[1]); rd = roads(sys.argv[2])
    hubs = st
    ends = {k: tuple(sorted((p[0], p[-1]))) for k, p in rd.items()}
    pairs = {tuple(sorted((x, y))) for p in rd.values() for x, y in zip(p, p[1:])}
    print('strips', len(st), 'hub-hub', len(hubs), 'roads', len(rd))
    print('roads whose endpoints are a hub strip', sum(e in hubs for e in ends.values()))
    print('roads with every step a hub strip', sum(all(tuple(sorted((x, y))) in hubs for x, y in zip(p, p[1:])) for p in rd.values()))
    print('hub strips matching consecutive road provinces', len(hubs & pairs), 'matching road endpoints', len(hubs & set(ends.values())))
    sample = sorted(hubs)[:10]; print('sample hub pairs', sample)
