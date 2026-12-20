# job maker for the half adders by gain control, fallback architecture (ROLE C4): SUM by difference (3 cells, 2 links), CARRY in series (2 cells, 1 link).
# usage: g_mkha.py cfg.json   (cfg: out_dir, tag, cell, N, npp, J, s1 (level for bit 1), s0 (level for bit 0), mode both|source,
#        A1, A2 (=0.0197), gS {A: link gain SUM}, gC {A: link gain CARRY}, d (base link delay, units), fs, efrac, noise_rng, nslots, rows ('full' | 'nf'))
import sys, json, math
cfg = json.load(open(sys.argv[1]))
TC = 1.0 / 0.247350
PAT = [(1, 1), (1, 0), (0, 1), (0, 0), (1, 0), (0, 1), (0, 0), (1, 1)]
nsl = cfg.get('nslots', 16)
bits = [PAT[k % 8] for k in range(nsl)]


def lev(bit):
    s = cfg['s1'] if bit else cfg['s0']
    return [s, s] if cfg['mode'] == 'both' else [s, 0.0]


rows_spec = []
A1, A2 = cfg['A1'], cfg.get('A2', 0.0197)
rows_spec.append(('nf_A1', A1, 0.0)); rows_spec.append(('nf_A2', A2, 0.0)); rows_spec.append(('noclock', 0.0, 0.0))
if cfg.get('rows', 'full') == 'full':
    for A, an in ((A1, 'A1'), (A2, 'A2')):
        for k in range(8):
            rows_spec.append((f'n1_{an}_{k}', A, 0.0038))
        for k in range(4):
            rows_spec.append((f'n2_{an}_{k}', A, 0.0076))
d = cfg.get('d', TC)
common = dict(cell=cfg['cell'], N=cfg['N'], npp=cfg['npp'], Tset=cfg.get('Tset', 60.0), nslots=nsl, fs=cfg.get('fs', 1.0),
              noise_rng=cfg.get('noise_rng', 4321), save_series=True, bits_ab=bits)
# SUM: cells 0 (A, bit a), 1 (B, bit b), 2 (C, unshifted); clock to 0 and 1; links 0->2 (delay d) and 1->2 (delay d + TC/2)
rowsS = []
for tag, A, nA in rows_spec:
    gk = cfg['gS'][('A1' if A == A1 else 'A2') if A > 0 else 'A1']
    rowsS.append(dict(tag=tag, J=cfg['J'], visc=True, A=A, noiseA=nA, dcell=[0, 1], efrac=cfg.get('efrac', 0.2),
                      sig=[[lev(a), lev(b), [0.0, 0.0]] for a, b in bits],
                      links=[[0, 2, gk, d], [1, 2, gk, d + TC / 2]]))
jobS = dict(common, C=3, links=[[0, 2, 0.0, d], [1, 2, 0.0, d + TC / 2]], rows=rowsS)
# CARRY: cells 0 (A, bit a, gets the clock), 1 (B, bit b); link 0->1 (delay d)
rowsC = []
for tag, A, nA in rows_spec:
    gk = cfg['gC'][('A1' if A == A1 else 'A2') if A > 0 else 'A1']
    rowsC.append(dict(tag=tag, J=cfg['J'], visc=True, A=A, noiseA=nA, dcell=[0], efrac=cfg.get('efrac', 0.2),
                      sig=[[lev(a), lev(b)] for a, b in bits], links=[[0, 1, gk, d]]))
jobC = dict(common, C=2, links=[[0, 1, 0.0, d]], rows=rowsC)
chain = cfg.get('carry_chain')           # e.g. ['a','a','b','b']: CARRY in series with several cells per bit (link k -> k+1, same gain)
if chain:
    nc = len(chain); lks = [[k, k + 1, 0.0, d] for k in range(nc - 1)]
    rowsC = []
    for tag, A, nA in rows_spec:
        gk = cfg['gC'][('A1' if A == A1 else 'A2') if A > 0 else 'A1']
        rowsC.append(dict(tag=tag, J=cfg['J'], visc=True, A=A, noiseA=nA, dcell=[0], efrac=cfg.get('efrac', 0.2),
                          sig=[[lev(a if c == 'a' else b) for c in chain] for a, b in bits], links=[[k, k + 1, gk, d] for k in range(nc - 1)]))
    jobC = dict(common, C=nc, links=lks, rows=rowsC)
o = cfg['out_dir']; t = cfg['tag']
if cfg.get('static'):      # static check: each row holds one input pair (a,b) in all slots (no switching), noise-free, drives A1 and A2
    ns = cfg.get('nslots_static', 3)
    rS = []; rC = []
    for A, an in ((A1, 'A1'), (A2, 'A2')):
        for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)):
            base = dict(tag=f'st_{an}_{a}{b}', J=cfg['J'], visc=True, A=A, noiseA=0.0, efrac=cfg.get('efrac', 0.2))
            rS.append(dict(base, dcell=[0, 1], sig=[[lev(a), lev(b), [0.0, 0.0]]] * ns, links=[[0, 2, cfg['gS'][an], d], [1, 2, cfg['gS'][an], d + TC / 2]]))
            rC.append(dict(base, dcell=[0], sig=[[lev(a), lev(b)]] * ns, links=[[0, 1, cfg['gC'][an], d]]))
    cs = dict(common, nslots=ns, bits_ab=None)
    json.dump(dict(cs, C=3, links=[[0, 2, 0.0, d], [1, 2, 0.0, d + TC / 2]], rows=rS), open(f'{o}\\{t}_SUMst.job.json', 'w'))
    json.dump(dict(cs, C=2, links=[[0, 1, 0.0, d]], rows=rC), open(f'{o}\\{t}_CARRYst.job.json', 'w'))
    print('static jobs written'); sys.exit(0)
json.dump(jobS, open(f'{o}\\{t}_SUM.job.json', 'w')); json.dump(jobC, open(f'{o}\\{t}_CARRY.job.json', 'w'))
print(len(rowsS), 'rows each;', f'{o}\\{t}_SUM.job.json', f'{o}\\{t}_CARRY.job.json')
