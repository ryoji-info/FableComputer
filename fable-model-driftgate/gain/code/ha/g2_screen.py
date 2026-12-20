# Round 2, E1: screen of held states (no switching) with the burst clock through the top gate. New file.
# make:    g2_screen.py make <outdir> <tag> <f list> <s list> <A list> [sd]      (one job per bias)
# analyse: g2_screen.py an <outdir>
# Each state (f, s on the source-side gate, drain-side static sd, A): 1 noise-free row + 2 thermal rows, 9 slots (8 counted).
# Z(s) = mean noise-free phasor over counted slots; N(s) = per-component spread: rms over counted slots and rows of |Z_noisy - Z_nf| / sqrt(2).
# Estimate for a pair (s0, s1) at the same f, A, sd: E = |Z(s1) - Z(s0)| / (2 sqrt(N(s0)^2 + N(s1)^2)), per read end; the best read end.
import os, sys, json, glob, itertools
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import numpy as np
JTH = 0.11950
SEED0 = 350000          # screen seeds: 350000 + running index (fixed before the runs; NOTES2)


def make(outdir, tag, fl, sl, Al, sd=0.0, seed_base=SEED0):
    os.makedirs(outdir, exist_ok=True)
    k = seed_base
    for f in fl:
        rows = []
        for s in sl:
            for A in Al:
                base = dict(J=f * JTH, A=A, bits=[0] * 9, lv0=[s, sd], lv1=[s, sd])
                key = f'f{f}_s{s:+.2f}_A{A}_d{sd:+.2f}'
                rows.append(dict(base, tag=key + '_nf', noiseA=0.0, seed=0))
                for i in range(2):
                    rows.append(dict(base, tag=key + f'_n{i}', noiseA=0.0038, seed=k)); k += 1
        job = dict(cell='G1', N=99, npp=400, Tset=150.0, nslots=9, feed='top', rows=rows)
        fn = os.path.join(outdir, f'{tag}_f{f}.job.json')
        if os.path.exists(fn):
            raise SystemExit('exists ' + fn)
        json.dump(job, open(fn, 'w')); print(fn, len(rows), 'seeds up to', k - 1)


def analyse(outdir):
    st = {}
    for fn in glob.glob(os.path.join(outdir, '*.json')):
        if fn.endswith('.job.json') or fn.endswith('screen_an.json'):
            continue
        d = json.load(open(fn)); Z = np.array(d['Zre']) + 1j * np.array(d['Zim'])
        for b, r in enumerate(d['job']['rows']):
            key, kind = r['tag'].rsplit('_', 1)
            e = st.setdefault(key, dict(f=r['J'] / JTH, s=r['lv0'][0], sd=r['lv0'][1], A=r['A'], nf=None, nz=[], umax=0.0,
                                        slow=d['slow0'][b]))
            e['umax'] = max(e['umax'], d['umax'][b])
            if kind == 'nf':
                e['nf'] = Z[b][:, 1:]
            else:
                e['nz'].append(Z[b][:, 1:])
    for e in st.values():
        e['Z'] = e['nf'].mean(axis=1)                                        # (ntr,)
        dev = np.concatenate([z - e['nf'] for z in e['nz']], axis=1)
        e['N'] = np.sqrt(np.mean(np.abs(dev) ** 2, axis=1) / 2)
        e['ripple'] = np.abs(e['nf'] - e['Z'][:, None]).max(axis=1)        # slot-to-slot change without noise (should be ~0)
    groups = {}
    for k, e in st.items():
        groups.setdefault((round(e['f'], 3), e['A'], e['sd']), []).append(e)
    pairs = []
    for (f, A, sd), es in groups.items():
        for e0, e1 in itertools.permutations(es, 2):
            if not (e0['s'] <= 0.0 and e1['s'] >= 0.10):
                continue
            Ev = np.abs(e1['Z'] - e0['Z']) / (2 * np.sqrt(e0['N'] ** 2 + e1['N'] ** 2))
            i = int(np.argmax(Ev))
            pairs.append(dict(f=f, A=A, sd=sd, s0=e0['s'], s1=e1['s'], E=float(Ev[i]), i_tr=i, E_all=Ev.tolist(),
                              umax=max(e0['umax'], e1['umax']), slow=min(e0['slow'], e1['slow']),
                              dphase=float(np.degrees(np.angle(e1['Z'][i] / e0['Z'][i]))), Z0=float(abs(e0['Z'][i])), Z1=float(abs(e1['Z'][i])),
                              N0=float(e0['N'][i]), N1=float(e1['N'][i])))
    pairs.sort(key=lambda p: -p['E'])
    states = [dict(f=e['f'], s=e['s'], sd=e['sd'], A=e['A'], absZ=np.abs(e['Z']).tolist(), argZ=np.degrees(np.angle(e['Z'])).tolist(),
                   N=e['N'].tolist(), umax=e['umax'], slow=e['slow'], ripple=e['ripple'].tolist()) for e in st.values()]
    json.dump(dict(states=states, pairs=pairs), open(os.path.join(outdir, 'screen_an.json'), 'w'), indent=0)
    ok = [p for p in pairs if p['umax'] <= 0.386 and p['slow'] >= 0.429]
    print('states', len(states), 'pairs', len(pairs), 'admissible-by-umax/slow', len(ok))
    for p in ok[:25]:
        print(f"f {p['f']} A {p['A']} sd {p['sd']:+.2f} s0 {p['s0']:+.2f} s1 {p['s1']:+.2f} E {p['E']:.2f} tr#{p['i_tr']} umax {p['umax']:.3f} "
              f"slow {p['slow']:.3f} dphi {p['dphase']:.1f} |Z| {p['Z0']:.3f}/{p['Z1']:.3f} N {p['N0']:.4f}/{p['N1']:.4f}")
    return pairs


if __name__ == '__main__':
    if sys.argv[1] == 'make':
        fl = [float(x) for x in sys.argv[4].split(',')]; sl = [float(x) for x in sys.argv[5].split(',')]
        Al = [float(x) for x in sys.argv[6].split(',')]; sd = float(sys.argv[7]) if len(sys.argv) > 7 else 0.0
        sb = int(sys.argv[8]) if len(sys.argv) > 8 else SEED0
        make(sys.argv[2], sys.argv[3], fl, sl, Al, sd, sb)
    else:
        analyse(sys.argv[2])
