# End check: both packages against the lists of hashes made before the round; and no __pycache__ in them, in the driver's folder or in mine.
import hashlib, os, re, time
C = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common')
for part, root in (('part6', (os.environ.get('DRIFTGATE') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'fable-model-driftgate'))), ('part5', (os.environ.get('DUALGATE') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'fable-model-dualgate')))):
    want = {}
    for l in open(os.path.join(C, part + '_package_before.sha256'), encoding='utf-8-sig'):
        m = re.match(r'^\s*([0-9a-fA-F]{64})[\s,]+(\d+)[\s,]+(.+?)\s*$', l)
        if m:
            want[m.group(3).replace('/', '\\').lower()] = (m.group(1).lower(), int(m.group(2)))
    have, caches = {}, []
    for d, ds, fs in os.walk(root):
        if '.git' in ds:
            ds.remove('.git')
        caches += [os.path.join(d, x) for x in ds if x == '__pycache__']
        for f in fs:
            p = os.path.join(d, f); have[os.path.relpath(p, root).lower()] = p
    bad = [k for k, (h, s) in want.items() if k not in have or os.path.getsize(have[k]) != s or hashlib.sha256(open(have[k], 'rb').read()).hexdigest() != h]
    new = sorted(set(have) - set(want))
    print('%s: %d files in the list, %d in the folder; changed or missing %d %s; not in the list %d %s; __pycache__ %d' % (part, len(want), len(have), len(bad), bad[:5], len(new), new[:5], len(caches)))
for r in (os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'first'), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'contact')):
    print(r, '__pycache__ folders:', sum('__pycache__' in ds for _, ds, _ in os.walk(r)))
print(time.strftime('%Y-%m-%d %H:%M:%S'))
