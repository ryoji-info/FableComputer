# Part VI study3 gain role: drivers for GSim (continuous wave, bursts, growth rates). New file.
import os, sys, math, json, time
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
os.environ.setdefault('T2_CASE', '1thz')
import numpy as np, torch
import ha_engine as E
import g_engine as G

AX99 = 76.8937          # Part V's input axis for MC99 s2_2_2 (MODEL.md section 6); used only for burst phases
NU0, TEE, TAU = E.NU0, E.TAU_EE, E.TAU
assert E.TAU == 3.4359 and E.NU0 == 0.01544 and E.TAU_EE == 0.3356


def mat(visc, B):
    nu = [NU0 if v else 0.0 for v in np.broadcast_to(np.asarray(visc, bool), (B,))]
    return dict(tau=[TAU] * B, nu0=nu, tau_ee=[TEE] * B)


def mk(cell, N, npp, rows, C=1, **kw):
    """rows: list of dicts with J, visc, sig (s1,s2) static; returns GSim (visc on: per-row nu0, 0 = inviscid exactly)."""
    B = len(rows)
    sig0 = np.array([[r.get('sig', (0.0, 0.0))] * C if np.ndim(r.get('sig', (0.0, 0.0))) == 1 else r['sig'] for r in rows], float)
    m = mat([r.get('visc', True) for r in rows], B)
    return G.GSim(N, npp, [cell] * B, J=[r['J'] for r in rows], sig0=sig0, C=C, visc=True,
                  dec=max(1, npp // 150), **m, **kw)


def ph(t, y, w, t1, nper=1):
    """phasor of y at angular frequency w over nper whole periods ending at t1: y = Im(Z e^{iwt})."""
    T = 2 * math.pi / w
    m = (t >= t1 - nper * T - 1e-9) & (t < t1 - 1e-9)
    return 2j * np.tensordot(np.exp(-1j * w * t[m]), y[m] - y[m].mean(axis=0), axes=(0, 0)) / m.sum()


def cw(cell, N, npp, rows, Tset=150.0, Tdrv=250.0, dev_note=''):
    """continuous wave at the clamp: row keys J, visc, sig, A, fr (drive / carrier frequency), phi.
    Settles Tset with no drive, then drives Tdrv. Returns per row Z (at the drive frequency, last 2 periods), Zm (the same 20
    drive periods earlier: settle check), umax over the driven part, landau, and Zfree (carrier phasor at the end of settling)."""
    B = len(rows)
    A = np.array([r.get('A', 0.002) for r in rows]); fr = np.array([r.get('fr', 1.0) for r in rows])
    phi = np.array([r.get('phi', 0.0) for r in rows])
    t_on = Tset

    def inp(t):
        tt = t[:, None]
        ramp = np.clip((tt - t_on) / 4.0, 0, 1); ramp = 0.5 * (1 - np.cos(np.pi * ramp))
        return (A[None] * ramp * np.sin(E.W0 * fr[None] * tt + phi[None]))[:, :, None]
    GS = np.array([r.get('gs', [0.0, 0.0, 0.0]) for r in rows], float)     # AC gate swings of h_ref (W1, W2, top), Q7/Q8
    gsw = None
    if np.any(GS != 0):
        def gsw(t):
            tt = t[:, None]
            ramp = np.clip((tt - t_on) / 4.0, 0, 1); ramp = 0.5 * (1 - np.cos(np.pi * ramp))
            s = ramp * np.sin(E.W0 * fr[None] * tt + phi[None])          # (nt,B)
            return (s[:, :, None] * GS[None])[:, :, None, :]
    sim = mk(cell, N, npp, rows, inp=inp, gsw=gsw)
    n1 = int(math.ceil(Tset / sim.dt)); sim.run(n1)
    t, y = sim.series(); sim.ys, sim.ts = [], []
    zf = ph(t, y[:, :, 0], E.W0, t[-1] + sim.dt * sim.dec, 2)
    sim.umax.zero_()
    n2 = int(math.ceil(Tdrv / sim.dt)); sim.run(n2)
    t, y = sim.series()
    tend = t[-1] + sim.dt * sim.dec
    Z = np.array([ph(t, y[:, b, 0], E.W0 * fr[b], tend, 2) for b in range(B)])
    Zm = np.array([ph(t, y[:, b, 0], E.W0 * fr[b], tend - 20 * 2 * math.pi / (E.W0 * fr[b]), 2) for b in range(B)])
    return dict(Z=Z, Zm=Zm, umax=sim.umax_np()[:, 0], landau=sim.landau()[:, 0], Zfree=zf, dead=sim.dead.copy(), t=t, y=y[:, :, 0])


def growth(cell, N, npp, rows, T=200.0, seed=1e-4, fit=(0.5, 1.0)):
    """free growth/decay of a small disturbance: no drive, h += seed sin(pi x / 2L); rate from log amplitude per carrier period
    (sqrt(2) x rms of the demeaned drain density) fitted over the fraction `fit` of the run. Returns rate (1/unit), freq (from zero crossings)."""
    sim = mk(cell, N, npp, rows)
    L = torch.tensor(sim.L, dtype=E.DT, device=E.DEV).reshape(-1, 1, 1)
    x = torch.tensor(np.clip(sim.x, 0, sim.L[:, None]), dtype=E.DT, device=E.DEV).unsqueeze(1)
    sim.h = sim.h + seed * torch.sin(math.pi * x / (2 * L))
    sim.run(int(math.ceil(T / sim.dt)))
    t, y = sim.series(); y = y[:, :, 0]
    TC = E.TC; nper = int(t[-1] // TC)
    amp = []; tc = []
    for k in range(nper):
        m = (t >= k * TC) & (t < (k + 1) * TC)
        yy = y[m] - y[m].mean(axis=0)
        amp.append(np.sqrt(2) * np.sqrt((yy ** 2).mean(axis=0))); tc.append((k + 0.5) * TC)
    amp = np.array(amp); tc = np.array(tc)
    sel = (tc >= fit[0] * t[-1]) & (tc <= fit[1] * t[-1])
    rate = np.array([np.polyfit(tc[sel], np.log(amp[sel, b] + 1e-300), 1)[0] for b in range(y.shape[1])])
    fq = []
    for b in range(y.shape[1]):
        m = t >= fit[0] * t[-1]; yy = y[m, b] - y[m, b].mean(); tt = t[m]
        zc = tt[1:][(yy[:-1] < 0) & (yy[1:] >= 0)]
        fq.append((len(zc) - 1) / (zc[-1] - zc[0]) / E.F0 if len(zc) > 2 else float('nan'))
    return dict(rate=rate, fr=np.array(fq), amp=amp, tc=tc, umax=sim.umax_np()[:, 0])


def jsonable(o):
    if isinstance(o, dict):
        return {k: jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, np.ndarray):
        return jsonable(o.tolist())
    if isinstance(o, complex):
        return [o.real, o.imag]
    if isinstance(o, (np.floating, np.integer, np.bool_)):
        return o.item()
    return o
