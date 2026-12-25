# Survey of all row files of the second version: what each file holds, against the plan. No phasor is read here.
import json, os, glob, collections, hashlib
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'first', 'rows2')
order = ['tune', 'test', 'half', 'more', 'step', 'same', 'own', 'fine']
files = sorted(glob.glob(os.path.join(R, '*.json')), key=lambda f: (order.index(os.path.basename(f).split('_')[0]), f))
allseeds = collections.defaultdict(list)
for f in files:
    raw = open(f, 'rb').read()
    d = json.loads(raw)
    j = d['job']; rows = j['rows']
    g = collections.Counter()
    for r in rows:
        g[(r['set'], r['kind'], r['clock'], r['noise_scale'], r['noise'], r['W'], r['W_um'], r['W_um_equivalent'], r['arm'])] += 1
        if r['noise_scale'] > 0:
            allseeds[r['seed']].append((os.path.basename(f), r['tag']))
    print('%-18s rows %d cells %d steps %d dt %.6f hold %s dead %d written %s sha256 %s' % (os.path.basename(f), len(rows), j['cells'], j['steps_per_half_period'], j['dt'],
          j['hold_steps'], sum(d['dead']), d['time'], hashlib.sha256(raw).hexdigest()[:16]))
    for k, n in g.items():
        print('      ', k, n)
print('different seeds', len(allseeds), 'seeds used more than once', sum(len(v) > 1 for v in allseeds.values()))
