# Package HA copy of study/fa/fa_core.py (18 Dec 2026). CHANGES (package HA): imports ha_engine (= LG's engine + device option) instead of FA's
# cc_engine copy; the drive tables are created on the engine's device; slot default 58.58 (LG / HA standard) instead of 58.581; results in study/ha.
# Package FA core: ONE gated cell (C = 1) of cc_engine (copy in study/fa, step unchanged) with a per-setting window.
# Only the drive tables are replaced (subclass FSim._tables): per setting b
#   S (slot length, units), on (duty), edge (rise/fall time, units), shape ('cos' raised cosine | 'lin' linear | 'cos2' sin^4-like
#   smoother), toff (window start shifted by toff against the global pump/carrier clock = the pump's start phase against the window:
#   pump phase at window start = 2 w0 toff), mask (list of 0/1 per slot: pump window present or not), amps (signed input amplitude per
#   slot, input = amps[j] * w(t) * sin(w0 t + axis) with the SAME window), noiseA and nseed (64 tones F0 +-25 %, as cc_engine),
#   cw (continuous pump with a ramp `ramp` units long, no window), Kscale_S (multiplies K over the two S stretches: FA-5).
# Read-out as rows.py: phasor of the drain over the last carrier period ending 4 units inside the plateau's end.
import sys, os, json, time, math, numpy as np, torch
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
os.environ['T2_CASE'] = '1thz'
os.environ.setdefault('T2_SLOT', '58.58')
import ha_engine as E
if not (os.environ.get('T2_TAU') or os.environ.get('P6_NU0') or os.environ.get('P6_TAU_EE')):   # Part VI: asserts kept for Part V's case
    assert E.TAU == 3.4359 and E.NU0 == 0.01544 and E.TAU_EE == 0.3356
assert E.LU_NM == 576.62
SLOT0 = 58.58
BITS8 = [+1, -1, -1, +1, -1, +1, +1, -1]


def add_cell(name, lens_nm, Ks, pedge_nm):
    E.CELLS[name] = (list(lens_nm), list(Ks))
    E.PEDGE_CELL[name] = pedge_nm


def win(tloc, S, on, edge, shape, mask):
    tloc = np.asarray(tloc, dtype=float)
    j = np.floor(tloc / S)
    ph = tloc - j * S
    Ton = on * S
    if shape == 'cos':
        up = lambda x: 0.5 * (1 - np.cos(np.pi * x))
    elif shape == 'lin':
        up = lambda x: x
    else:  # 'cos2': smoother (zero slope and curvature at the ends)
        up = lambda x: x - np.sin(2 * np.pi * x) / (2 * np.pi)
    ee = max(edge, 1e-9)
    w = np.where(ph < edge, up(np.clip(ph / ee, 0, 1)),
                 np.where(ph < Ton - edge, 1.0, np.where(ph < Ton, up(np.clip((Ton - ph) / ee, 0, 1)), 0.0)))
    ji = j.astype(int)
    m = np.array(list(mask) + [0])
    ok = (tloc >= 0) & (ji < len(mask))
    w = np.where(ok, w * m[np.clip(ji, 0, len(mask))], 0.0)
    return w, ji


class FSim(E.Sim):
    def set_cfg(self, cfgs):
        self.cfgs = cfgs
        for b, c in enumerate(cfgs):
            rng = np.random.default_rng(int(c.get('nseed', 1234)))
            self.nph[b, 0] = rng.uniform(0, 2 * np.pi, size=64)

    def _tables(self, n0, nt):
        B = self.B
        t = (n0 + np.arange(nt)) * self.dt
        Ep = np.zeros((nt, B, 1)); x = np.zeros((nt, B, 1))
        for b, c in enumerate(self.cfgs):
            tl = t - c.get('toff', 0.0)
            S, on, edge, shape = c.get('S', SLOT0), c.get('on', 0.8), c.get('edge', 4.0), c.get('shape', 'cos')
            ns = c['nslots']
            if c.get('cw', False):
                r = c.get('ramp', 0.0)
                w = np.where(t < r, 0.5 * (1 - np.cos(np.pi * t / max(r, 1e-9))), 1.0)
            else:
                w, _ = win(tl, S, on, edge, shape, c.get('mask', [1] * ns))
            Ep[:, b, 0] = w * np.sin(2 * E.W0 * t + math.radians(c.get('pphase_deg', 0.0)))
            amps = c.get('amps', None)
            if amps is not None and np.any(np.asarray(amps) != 0):
                wi, ji = win(tl, S, on, edge, shape, [1] * ns)
                a = np.array(list(amps) + [0.0])[np.clip(ji, 0, ns)]
                a = np.where((ji < 0) | (ji >= ns), 0.0, a)
                x[:, b, 0] += a * wi * np.sin(E.W0 * t + math.radians(c.get('axis_deg', 0.0)))
            nA = c.get('noiseA', 0.0)
            if nA > 0 and not self.dead[b]:
                arg = 2 * np.pi * self.nf[None, :] * t[:, None] + self.nph[b, 0][None]
                x[:, b, 0] += (nA / 8.0) * np.sin(arg).sum(axis=1)
        return (torch.tensor(Ep, dtype=E.DT, device=E.DEV), torch.tensor(x, dtype=E.DT, device=E.DEV))


def run(N, npp, cfgs, tag, ckpt=None, maxwall=1100.0, tail=0.03):
    """cfgs: list of dicts (cell, p, nslots and the keys above). Returns list of result dicts with slot phasors (or None if partial)."""
    B = len(cfgs)
    sim = FSim('MC', N, npp, [c['cell'] for c in cfgs], C=1, p=[c['p'] for c in cfgs], follow=1.0, gain=0.0,
               gated=True, nslots=1, seed=[c.get('seed', 0.0) for c in cfgs], visc=True, pi_bc='odd',
               nu0=E.NU0, tau_ee=E.TAU_EE, dec=max(1, npp // 150))
    sim.set_cfg(cfgs)
    for b, c in enumerate(cfgs):                  # FA-5: K over the S stretches scaled (cell as built, detuned)
        ks = c.get('Kscale_S', 1.0)
        if ks != 1.0:
            Ks = E.CELLS[c['cell']][1]
            Kb = sim.K[b, 0].cpu().numpy().copy()
            Kb[np.isclose(Kb, Ks[0])] = Ks[0] * ks
            sim.K[b, 0] = torch.tensor(Kb, dtype=E.DT, device=E.DEV)
    ttot = max((c['nslots'] * c.get('S', SLOT0) + c.get('toff', 0.0) + tail * SLOT0) if not c.get('cw', False) else c['tcw'] for c in cfgs)
    nsteps = int(math.ceil(ttot / sim.dt))
    t0 = time.time()
    if ckpt is not None and os.path.exists(ckpt):
        sim.load_state(torch.load(ckpt, weights_only=False, map_location=E.DEV))
        print(f'{tag}: resumed at step {sim.n} of {nsteps}', flush=True)
    if sim.n == 0:
        sim.run(1000)
        print(f'{tag}: TIMING 1000 steps {time.time()-t0:.1f}s -> estimate {(time.time()-t0)*nsteps/1000:.0f}s for {nsteps} steps, B={B}', flush=True)
    seg = 40 * 2 * npp
    while sim.n < nsteps and time.time() - t0 < maxwall:
        sim.run(min(seg, nsteps - sim.n))
        if ckpt is not None:
            torch.save(sim.state_dict(), ckpt + '.tmp'); os.replace(ckpt + '.tmp', ckpt)
    if sim.n < nsteps:
        print(f'{tag}: PARTIAL at {sim.n}/{nsteps}, run again to resume', flush=True)
        return None
    t, y = sim.series()
    um = sim.umax_np()
    ns = (2 * npp) // sim.dec
    dts = sim.dt * sim.dec
    out = []
    for b, c in enumerate(cfgs):
        r = dict(c)
        r['umax'] = float(um[b, 0]); r['dead'] = bool(sim.dead[b])
        if c.get('cw', False):
            nper = int(c['tcw'] / E.TC)
            Zs = [abs(2j * np.sum(np.exp(-1j * E.W0 * t[k * ns:(k + 1) * ns]) * y[k * ns:(k + 1) * ns, b, 0]) / ns) for k in range(nper)]
            r['Zabs_per_period'] = [float(z) for z in Zs]
        else:
            S, on, edge = c.get('S', SLOT0), c.get('on', 0.8), c.get('edge', 4.0)
            Z = []
            for j in range(c['nslots']):
                te = c.get('toff', 0.0) + j * S + on * S - edge - 4.0
                i1 = int(math.floor(te / dts + 1e-9)); i0 = i1 - ns
                Z.append(2j * np.sum(np.exp(-1j * E.W0 * t[i0:i1]) * y[i0:i1, b, 0]) / ns)
            Z = np.array(Z)
            r['Zre'] = Z.real.tolist(); r['Zim'] = Z.imag.tolist()
        out.append(r)
    print(f'{tag}: {B} settings, {nsteps} steps, {time.time()-t0:.0f}s, umax max {um.max():.4f}, dead {int(sim.dead.sum())}', flush=True)
    if ckpt is not None and os.path.exists(ckpt):
        os.remove(ckpt)
    return out


def Zof(r):
    return np.array(r['Zre']) + 1j * np.array(r['Zim'])
