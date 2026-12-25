# Rule 3 of the brief: compare Part VI's package with common\package_before.sha256 (hash, size, relative path) and look for
# __pycache__ folders in the package and in my own folder.  Also: are the row files, the driver's result and my own data files
# still those that I read.
import hashlib, os, datetime

PACK = (os.environ.get('DRIFTGATE') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'fable-model-driftgate'))
LIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common', 'package_before.sha256')
HERE = os.path.dirname(os.path.abspath(__file__))
F2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'first2')


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


say = []
want = {}
for line in open(LIST, encoding='utf-8-sig'):
    line = line.rstrip('\r\n')
    if not line.strip():
        continue
    h, size, rel = line.split(None, 2)
    rel = rel.strip().replace('/', '\\')
    assert rel not in want, rel
    want[rel] = (h.lower(), int(size))
have = {}
pyc = []
for d, sub, files in os.walk(PACK):
    for s in sub:
        if s == '__pycache__':
            pyc.append(os.path.join(d, s))
    for f in files:
        p = os.path.join(d, f)
        have[os.path.relpath(p, PACK)] = p
new = sorted(set(have) - set(want))
gone = sorted(set(want) - set(have))
changed = []
for r in sorted(set(want) & set(have)):
    if os.path.getsize(have[r]) != want[r][1] or sha(have[r]) != want[r][0]:
        changed.append(r)
say.append('package: %d files in the list, %d in the package; new %d, missing %d, changed %d; folders __pycache__ in it %d'
           % (len(want), len(have), len(new), len(gone), len(changed), len(pyc)))
for name, l in (('new', new), ('missing', gone), ('changed', changed), ('__pycache__', pyc)):
    for x in l:
        say.append('   %s: %s' % (name, x))
mine = [os.path.join(d, s) for d, sub, _ in os.walk(HERE) for s in sub]
say.append('folders inside my own folder: %d %s' % (len(mine), mine))
f2 = [os.path.join(d, s) for d, sub, _ in os.walk(F2) for s in sub if s == '__pycache__']
say.append('folders __pycache__ in first2: %d %s' % (len(f2), f2))
expect = {
    os.path.join(HERE, 'recount_first.json'): '382248941ae341342626641ffb3c6305b44d0b06e05d56a5de0db1579ee708a1',
    os.path.join(HERE, 'recount_first_details.json'): 'a5fb959994f8544d00263fddaaaabff80d7a0acc3532feba92db81cf25cd6da5',
    os.path.join(F2, 'result_first.json'): 'b9a30583a33716ddd7970bc7c33ad833717add637aaad1becf6f408531fdd7ee',
}
for p, h in expect.items():
    say.append('%s: %s' % (os.path.relpath(p, os.path.dirname(HERE)), 'the same as recorded' if sha(p) == h else 'DIFFERS from the record'))
# row files against the hashes in first2\ROWS.md
import re
txt = open(os.path.join(F2, 'ROWS.md'), encoding='utf-8').read()
hs = set(re.findall(r'\b[0-9a-f]{64}\b', txt.lower()))
n = 0
for f in ['tune_0', 'tune_1', 'test_0', 'test_1', 'test_2', 'test_3', 'test_4', 'quarter_0', 'quarter_1', 'quarter_2']:
    h = sha(os.path.join(F2, 'rows', f + '.json'))
    ok = h in hs
    n += ok
    if not ok:
        say.append('   row file %s: hash not in ROWS.md (%s)' % (f, h))
say.append('row files whose hash stands in ROWS.md: %d of 10' % n)
say.append('checked ' + datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
t = '\n'.join(say)
print(t)
open(os.path.join(HERE, 'p1_package_check.log'), 'w', encoding='utf-8', newline='\n').write(t + '\n')
