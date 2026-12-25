# Rest of the seed check: the second code of the package writes a key "seedbase"; arm A takes seedbase, arm B seedbase + 1
# (control\second_rows.py line 20, phase\code\r3_rows.py line 54, phase\code\r2_grid.py line 43).  Is any seed of the first code's new
# rows one of these?  Also a wider test: is any new seed within 9 of a seedbase, or in the range of any seed of the package.
import json, os
from m1_recount import load_rows, HERE

PKG = (os.environ.get('DRIFTGATE') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'fable-model-driftgate'))
base, plain = set(), set()


def walk(o, key=None):
    if isinstance(o, dict):
        for k, v in o.items():
            walk(v, k)
    elif isinstance(o, list):
        for v in o:
            walk(v, key)
    elif isinstance(o, (int, float)) and not isinstance(o, bool) and key:
        if key.lower() == 'seedbase':
            base.add(int(o))
        elif 'seed' in key.lower():
            plain.add(int(o))


for dp, dn, fn in os.walk(PKG):
    for f in fn:
        if f.endswith('.json'):
            t = open(os.path.join(dp, f), encoding='utf-8').read()
            if 'seed' in t.lower():
                walk(json.loads(t))
rows, tr = load_rows()
new = {r['seed'] for r in rows if r['scale'] > 0 and 'src' not in r}
real = {b + i for b in base for i in (0, 1)}
wide = {b + i for b in base for i in range(-9, 10)}
txt = ['seedbase values in the package: %d (from %d to %d); seeds that follow from them: %d' % (len(base), min(base), max(base), len(real)),
       'other seeds in the package: %d (from %d to %d)' % (len(plain), min(plain), max(plain)),
       'seeds of the new rows of the first code: %d (from %d to %d)' % (len(new), min(new), max(new)),
       'new seeds that are a seedbase or seedbase + 1: %d' % len(new & real),
       'new seeds within 9 of a seedbase: %d' % len(new & wide),
       'new seeds among all other seeds of the package: %d' % len(new & plain)]
print('\n'.join(txt))
open(os.path.join(HERE, 'r5_second_code_seeds.log'), 'w', encoding='utf-8', newline='\n').write('\n'.join(txt) + '\n')
