# After the last run: the driver's files against its list hashes2.log, my result file against its hash, both packages against their lists.
import hashlib, os, re, runpy, time
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'first'); H = os.path.dirname(os.path.abspath(__file__)); ok, bad = 0, []
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
for l in open(os.path.join(F, 'hashes2.log'), encoding='utf-8-sig', errors='replace'):
    m = re.search(r'([0-9a-fA-F]{64})', l)
    if m:
        name = next((w for w in re.split(r'[\s,|]+', l) if '.' in w and os.path.exists(os.path.join(F, w))), None)
        if name is None: bad.append('no such file: ' + l.strip()[:120])
        elif sha(os.path.join(F, name)) == m.group(1).lower(): ok += 1
        else: bad.append(name)
print('files of hashes2.log unchanged %d, changed %s, %s' % (ok, bad, time.strftime('%H:%M:%S')))
r = [x for x in os.listdir(os.path.join(F, 'rows2')) if x.endswith('.json')]; L = open(os.path.join(F, 'hashes2.log'), encoding='utf-8-sig', errors='replace').read()
print('row files %d, of them named in hashes2.log %d' % (len(r), sum(x in L for x in r)))
assert sha(os.path.join(F, 'result2_first.json')) == '7f3be50b65063f4ebde50cc624e3b273cf28fd87c62975004fc908ae1ec29b89'
assert sha(os.path.join(H, 'recount_first.json')) == '4c8c80ca155bd19cc9d2f2e28cb273e48ee1a49403be6ffd2f8cea9dd279462d'
print('result2_first.json and recount_first.json are the files that were compared')
runpy.run_path(os.path.join(H, 'check_packages.py'))
print('packages checked', time.strftime('%H:%M:%S'))