# -*- coding: utf-8 -*-
"""g_eval.py: the first sitting's main measurements on one network, on the graphics card (second sitting, G3; also the small network
again on the card, for the side-by-side table of G4).

usage: with_gpu.py err_eval PY_VENV -B -X utf8 g_eval.py <network> <minutes> [part ...]
parts (in this order by default): base rates analogue pass layers single where last inside cases
  base     8-bit blocks against none, Q8_0 against odd form, the blocks' own signal to error per matrix (d1_sweep.py "base")
  rates    wrong counts at a rate p, rows of 16 with parity (D16) 1e-9 ... 1e-1; A2 and D1 at five rates (d1_sweep.py "rates")
  analogue dense noise (A8) at 5 ... 50 dB (d1_sweep.py "analogue");  pass  lane arch's pass line of D1, D8, D16, D32, A2
  layers   errors into one block or all: error over signal of the residual stream after every block (d3_layers.py)
  single   one wrong read of D16 per window (d1_single.py)
  where    errors in one place only (d1_sweep.py "where")
  last     D2 (a): only the last read noisy, largest output taken, against sampling at a temperature (d2_seeds.py "last")
  inside   D2 (b): noise in all matrices but the head, 64 draws (d2_seeds.py "inside")
  cases    the case list card\\g_cases.json with the first sitting's rule (d1_cases.py; rates below 1e-9 or above 1e-1 are placed)
Every case: 16 held-out windows (2,048 scored positions), 20 draws (64 in "inside"); fixed errors 4 windows (512 positions), A8 with
fixed errors 8 windows (1,024), 20 patterns.  Seeds as the first sitting (seed_of(key, draw)).  A job stops after <minutes> at the end
of a case and goes on from there when started again.  Results: card\\eval_<network>.jsonl, card\\single_<network>.json,
card\\layers_<network>.json.  Label: a small ternary network (one program)."""
import os
_th = os.environ.get("ERR_THREADS", "2")              # 1 for a processor job beside a card job of this lane (added 18:01)
os.environ["OMP_NUM_THREADS"] = _th; os.environ["MKL_NUM_THREADS"] = _th; os.environ["OPENBLAS_NUM_THREADS"] = _th
import sys, json, time, math
import numpy as np
import torch
import g_common as GC
import g_engine as G

# changed by the second subagent of the sitting (17:06 to 17:12 JST, by the file's times): options store=<name> and draws=<n> (only for short tests of the program),
# the case list card\g_cases2.json, the kinetic noise of hot arms in "last", the loss on all held-out windows in "base", and the parts
# "cases" (reads, A8 and the main fixed cases) and "cases_rest" (the other fixed cases).
net = sys.argv[1]; minutes = float(sys.argv[2])
opts = dict(a.split("=", 1) for a in sys.argv[3:] if "=" in a)
todo = [a for a in sys.argv[3:] if "=" not in a] or ["base", "rates", "analogue", "pass", "layers", "single", "where", "last", "inside", "cases"]
if "draws" in opts:
    os.environ["ERR_DRAWS"] = opts["draws"]
late = GC.stop_after(minutes)
eng = G.Engine(net); e80 = G.Engine(net, form="q80")
st = GC.Store(opts.get("store", "eval_" + net))
parts, pos, idx, tgt = GC.held()
z0 = eng.forward(idx); z80 = e80.forward(idx)
fl = lambda z: z[:, GC.FROM:].reshape(-1, 256)
tg = tgt[:, GC.FROM:].reshape(-1)
NET = dict(network=net, D=eng.D, L=eng.L, H=eng.H, FF=eng.FF, parameters=eng.parameters)
print(net, NET, "windows", len(pos), flush=True)


class Late(Exception):
    pass


def case(key, make, form="odd", draws=20, extra=None, tap=False, ii=None, tt=None, zz=None):
    if st.has(key):
        return st.d[key]
    if late():
        raise Late()
    if ii is None:
        ii, tt, zz = idx, tgt, (z0 if form == "odd" else z80)
    r = GC.run_case(eng if form == "odd" else e80, ii, tt, zz, make, key, draws, dict(extra or {}, **NET), tap)
    st.put(key, r); print(GC.line(key, r), flush=True)
    return r


def put_once(key, fn):
    if st.has(key):
        return st.d[key]
    if late():
        raise Late()
    r = fn(); st.put(key, dict(r, **NET)); print(key, "stored", flush=True)
    return r


# ------------------------------------------------------------------------------------------------ base
def base():
    ef = G.Engine(net, blocks8=False); zf = ef.forward(idx)
    o = {}
    for n, a, b in (("8-bit blocks (odd form) against no 8-bit blocks", zf, z0), ("8-bit blocks (Q8_0 form) against no 8-bit blocks", zf, z80), ("Q8_0 form against odd form", z0, z80), ("the same pass again", z0, eng.forward(idx))):
        c = G.compare(fl(a), fl(b), tg)
        o[n] = dict(kl=float(c["kl"].mean()), same_top=float(c["same"].mean()), loss_a=float(c["loss0"].mean()), loss_b=float(c["loss1"].mean()))
    p = torch.softmax(fl(z0).double(), -1)
    o["entropy of the output, nats"] = float(-(p * torch.log(p.clamp_min(1e-300))).sum(-1).mean()); o["mean largest probability"] = float(p.max(-1).values.mean())
    o["loss on the scored positions, nats per byte"] = float(G.compare(fl(z0), fl(z0), tg)["loss0"].mean())
    o["top byte right"] = float((fl(z0).argmax(-1).cpu() == tg).double().mean())
    for nm_, e_ in ((("odd form", eng), ("Q8_0 form", e80)) if eng.tern else ()):          # no 8-bit blocks in a full-precision network
        tp = {"blocks_probe": True}; e_.forward(idx, tap=tp)
        bl = tp["blocks"]; o["signal to error of the 8-bit blocks, dB, " + nm_] = {k: 10 * float(np.log10(a / b)) for k, (a, b) in bl.items()}
        o["signal to error of the 8-bit blocks, dB, %s, all matrices (power mean)" % nm_] = float(-10 * np.log10(np.mean([b / a for a, b in bl.values()])))
    # loss-optimal temperature on the scored positions (as out\temperature8.json: grid of 121 values from 0.5 to 2)
    zz = fl(z0).double().cpu(); grid = np.linspace(0.5, 2.0, 121)
    ls = [float(-torch.log_softmax(zz / T, -1).gather(-1, tg[:, None])[:, 0].mean()) for T in grid]
    o["temperature"] = dict(loss_at_T_1=float(-torch.log_softmax(zz, -1).gather(-1, tg[:, None])[:, 0].mean()), loss_optimal_T=float(grid[int(np.argmin(ls))]), loss_at_optimal_T=float(min(ls)))
    del ef
    # the loss on all held-out windows (check finding E11: 2,048 positions do not carry a difference of 0.01): every window of 257
    # bytes of the held-out tenths without overlap (data8.windows with a large count), all 256 positions scored; and on the same
    # windows from position 128 on
    import data8
    pa = data8.load(); allw = data8.windows(pa, GC.T, 100000); W = torch.from_numpy(data8.fetch(pa, allw, GC.T))
    s_all, s_128, n_all, n_128 = 0.0, 0.0, 0, 0
    for i in range(0, len(W), 32):
        w = W[i:i + 32]; z = eng.forward(w[:, :-1]).double(); t_ = w[:, 1:].to(z.device)
        l = -torch.log_softmax(z, -1).gather(-1, t_[..., None])[..., 0]
        s_all += float(l.sum()); n_all += l.numel(); s_128 += float(l[:, GC.FROM:].sum()); n_128 += l[:, GC.FROM:].numel()
    o["loss on all held-out windows"] = dict(windows=len(allw), positions=n_all, loss_all_positions=s_all / n_all, positions_from_128=n_128, loss_from_128=s_128 / n_128)
    return o


# ------------------------------------------------------------------------------------------------ single wrong read (d1_single.py)
def single():
    B, T = idx.shape
    rep = 4; big = idx.repeat(rep, 1); z0b = z0.repeat(rep, 1, 1)
    names = eng.names; blocks = np.array([eng.m[n].M * eng.m[n].N // 32 for n in names], dtype=float)

    class One(G.Base):
        def __init__(s, seed, slot=None):
            super().__init__(seed); n = B * rep
            s.mat = s.np.choice(len(names), n, p=blocks / blocks.sum()); s.tok = s.np.integers(0, T, n); s.slot = np.full(n, slot) if slot is not None else s.np.integers(0, 8, n)
            s.out = np.array([s.np.integers(0, eng.m[names[k]].M) for k in s.mat]); s.blk = np.array([s.np.integers(0, eng.m[names[k]].N // 32) for k in s.mat]); s.sg = s.np.choice([-1.0, 1.0], n)

        def add(s, name, m, q, d, y):
            k = names.index(name); r = np.nonzero(s.mat == k)[0]
            if len(r):
                y = y.clone(); i = torch.from_numpy(r * T + s.tok[r]).to(y.device); o = torch.from_numpy(s.out[r]).to(y.device); b = torch.from_numpy(s.blk[r]).to(y.device)
                y[i, o] += torch.from_numpy((s.sg[r] * 2.0 ** (s.slot[r] + 1)).astype(np.float32)).to(y.device) * d[i, b] * m.s[o, b // 4]
            return y

    def sample(passes, key, **kw):
        kl, ch, here, mats = [], [], [], []
        for r in range(passes):
            e = One(GC.seed_of("single " + key, r), **kw); z = eng.forward(big, e)
            c = G.compare(z0b.reshape(-1, 256), z.reshape(-1, 256)); k = c["kl"].view(B * rep, T).numpy(); s = (1 - c["same"]).view(B * rep, T).numpy()
            after = np.arange(T)[None] >= e.tok[:, None]
            kl.append((k * after).sum(1)); ch.append((s * after).sum(1)); here.append(k[np.arange(B * rep), e.tok]); mats += [names[i] for i in e.mat]
        return np.concatenate(kl), np.concatenate(ch), np.concatenate(here), np.array(mats)

    def row(kl, ch, here):
        q = lambda a: float(np.quantile(kl, a))
        return dict(samples=len(kl), mean_total_kl=float(kl.mean()), standard_error=float(kl.std(ddof=1) / np.sqrt(len(kl))), median=q(0.5), quantile_90=q(0.9), quantile_99=q(0.99), largest=float(kl.max()),
                    share_that_changes_a_top_token=float((ch > 0).mean()), changed_top_tokens_mean=float(ch.mean()), kl_at_the_position_itself=float(here.mean()))

    out = dict(what="one wrong read of D16 per window (as d1_single.py), on the card", label=GC.LABEL, network=net, reads_per_token_D16=int(blocks.sum() * 16), by_slot={})
    for k in range(8):
        a = sample(8, "slot %d" % k, slot=k); out["by_slot"]["2^%d" % k] = row(*a[:3])
    a = sample(48, "any"); out["any_read"] = row(*a[:3])
    out["by_matrix"] = {}
    for kd in ("q", "k", "v", "o", "gate", "up", "down", "head"):
        m = np.array([n.split(".")[-1] == kd for n in a[3]]); out["by_matrix"][kd] = dict(row(a[0][m], a[1][m], a[2][m]), share_of_the_reads=float(sum(b for n, b in zip(names, blocks) if n.split(".")[-1] == kd) / blocks.sum()))
    out["by_block"] = {}
    for i in range(eng.L):
        m = np.array([n.startswith("b%d." % i) for n in a[3]]); out["by_block"][str(i)] = row(a[0][m], a[1][m], a[2][m])
    mk = out["any_read"]["mean_total_kl"]
    out["prediction"] = dict(rule="mean KL per position = p * reads per token * mean total KL of one wrong read (small p)", kl_per_position_over_p=mk * out["reads_per_token_D16"], standard_error=out["any_read"]["standard_error"] * out["reads_per_token_D16"])
    json.dump(dict(out, **NET), open(os.path.join(GC.CARD, "single_%s.json" % net), "w", encoding="utf-8"), indent=1)
    return dict(any_read=out["any_read"], prediction=out["prediction"], by_block={k: v["mean_total_kl"] for k, v in out["by_block"].items()})


# ------------------------------------------------------------------------------------------------ layers (d3_layers.py)
def layers():
    kinds = ("q", "k", "v", "o", "gate", "up", "down")
    m = torch.zeros(idx.shape, dtype=torch.bool); m[:, GC.FROM:] = True; m = m.view(-1).to(eng.dev)
    t0 = {}; zc = eng.forward(idx, tap=t0)
    R0 = [r[m] for r in t0["res"]]; F0 = t0["final"][m]; Z0 = zc.view(-1, 256)[m]
    Zc = Z0 - Z0.mean(-1, keepdim=True)
    out = dict(what="as d3_layers.py, on the card", label=GC.LABEL, network=net, draws=20, positions=int(m.sum()), signal_power_of_the_stream=[float((r ** 2).mean()) for r in R0], rows=[])
    errs = {"D16 p=1e-3": lambda s, on: G.Reads(G.rate_pmf(1e-3), "D16", s, only=on), "analogue 25 dB": lambda s, on: G.Analogue(GC.sigma_of_db(25), s, only=on), "analogue 15 dB": lambda s, on: G.Analogue(GC.sigma_of_db(15), s, only=on)}
    for en, mk in errs.items():
        for place in ["all blocks"] + ["block %d" % i for i in range(eng.L)]:
            on = eng.names[:-1] if place == "all blocks" else ["b%s.%s" % (place.split()[1], k) for k in kinds]
            ND = 20; acc = np.zeros((ND, eng.L + 2)); kls = []
            for r in range(ND):
                t = {}; z = eng.forward(idx, mk(GC.seed_of("layers %s %s" % (en, place), r), on), tap=t)
                acc[r, :eng.L] = [float(((a[m] - b) ** 2).mean() / (b ** 2).mean()) for a, b in zip(t["res"], R0)]
                acc[r, eng.L] = float(((t["final"][m] - F0) ** 2).mean() / (F0 ** 2).mean())
                zz = z.view(-1, 256)[m]; dz = (zz - Z0); dz = dz - dz.mean(-1, keepdim=True); acc[r, eng.L + 1] = float((dz ** 2).mean() / (Zc ** 2).mean())
                kls.append(float(G.compare(Z0, zz)["kl"].mean()))
            out["rows"].append(dict(errors=en, put_into=place, error_over_signal_after_block=[float(x) for x in acc[:, :eng.L].mean(0)], sd=[float(x) for x in acc[:, :eng.L].std(0, ddof=1)],
                                    after_the_last_norm=float(acc[:, eng.L].mean()), logits=float(acc[:, eng.L + 1].mean()), kl=GC.stat(kls)))
        s = np.array([x["error_over_signal_after_block"] for x in out["rows"] if x["errors"] == en and x["put_into"] != "all blocks"]).sum(0); a = np.array([x for x in out["rows"] if x["errors"] == en][0]["error_over_signal_after_block"])
        k1 = sum(x["kl"]["mean"] for x in out["rows"] if x["errors"] == en and x["put_into"] != "all blocks"); ka = [x for x in out["rows"] if x["errors"] == en][0]["kl"]["mean"]
        out.setdefault("sum_rule", {})[en] = dict(sum_of_single_blocks=[float(x) for x in s], all_blocks_together=[float(x) for x in a], kl_sum_of_single_blocks=k1, kl_all_blocks=ka)
    json.dump(dict(out, **NET), open(os.path.join(GC.CARD, "layers_%s.json" % net), "w", encoding="utf-8"), indent=1)
    return dict(sum_rule=out["sum_rule"], first_block=[x for x in out["rows"] if x["put_into"] == "block 0"])


# ------------------------------------------------------------------------------------------------ D2 helpers (d2_seeds.py)
zD = fl(z0).double()
tgD = tg.to(zD.device)
nD = len(zD)


def p_max(z, sig, nodes=241, chunk=128):
    out = torch.zeros_like(z); sig = (sig * torch.ones_like(z)) if not torch.is_tensor(sig) else sig.expand_as(z).double()
    for a in range(0, len(z), chunk):
        zz, ss = z[a:a + chunk], sig[a:a + chunk]
        lo = (zz - 7.5 * ss).max(-1).values; hi = (zz + 7.5 * ss).max(-1).values
        v = lo[:, None] + (hi - lo)[:, None] * torch.linspace(0, 1, nodes, dtype=torch.float64, device=z.device)
        u = (v[:, :, None] - zz[:, None, :]) / ss[:, None, :]
        lc = torch.special.log_ndtr(u); tot = lc.sum(-1, keepdim=True)
        f = torch.exp(tot - lc - 0.5 * u * u) / (math.sqrt(2 * math.pi) * ss[:, None, :])
        out[a:a + chunk] = f.sum(1) * ((hi - lo) / (nodes - 1))[:, None]
    return out


def filt(p, k=20, top=0.95):
    s, i = p.sort(-1, descending=True)
    keep = torch.zeros_like(p, dtype=torch.bool)
    cs = s.cumsum(-1) - s
    m = (cs < top) & (torch.arange(p.shape[-1], device=p.device) < k)
    keep.scatter_(-1, i, m)
    return keep


def kl(a, b):
    return (torch.where(a > 0, a * (torch.log(a.clamp_min(1e-300)) - torch.log(b.clamp_min(1e-300))), torch.zeros_like(a))).sum(-1)


def tv(a, b):
    return 0.5 * (a - b).abs().sum(-1)


def best(f, lo, hi, it=40):
    g = (math.sqrt(5) - 1) / 2; a, b = math.log(lo), math.log(hi); c, d = b - g * (b - a), a + g * (b - a); fc, fd = f(math.exp(c)), f(math.exp(d))
    for _ in range(it):
        if fc < fd:
            b, d, fd = d, c, fc; c = b - g * (b - a); fc = f(math.exp(c))
        else:
            a, c, fc = c, d, fd; d = a + g * (b - a); fd = f(math.exp(d))
        if b - a < 1e-3:
            break
    return math.exp((a + b) / 2)


def describe(ref, got):
    k, t = kl(ref, got), tv(ref, got)
    am = zD.argmax(-1, keepdim=True)
    return dict(kl_ref_to_got=float(k.mean()), kl_got_to_ref=float(kl(got, ref).mean()), tv=float(t.mean()), tv_median=float(t.median()), tv_90=float(t.quantile(0.9)), tv_largest=float(t.max()),
                top_probability_ref=float(ref.gather(-1, am).mean()), top_probability_got=float(got.gather(-1, am).mean()), largest_difference_of_one_probability=float((ref - got).abs().max()),
                loss_ref=float(-torch.log(ref.gather(-1, tgD[:, None])[:, 0].clamp_min(1e-300)).mean()), loss_got=float(-torch.log(got.gather(-1, tgD[:, None])[:, 0].clamp_min(1e-300)).mean()),
                probability_ref_gives_to_what_got_never_gives=float(torch.where(got < 1e-6, ref, torch.zeros_like(ref)).sum(-1).mean()))


def head_std():
    keep = {}

    class Tap(G.Base):
        def __init__(s): super().__init__(0, ["head"])

        def add(s, name, m, q, d, y):
            keep["u"] = G.Analogue(1.0, 0).std(m, d); return y
    eng.forward(idx, Tap())
    return keep["u"].view(len(idx), -1, 256)[:, GC.FROM:].reshape(-1, 256).double()


def last():
    pT = lambda T: torch.softmax(zD / T, -1)
    unit = head_std()
    put_once("unit head noise", lambda: dict(what="standard deviation of an output of the head per step of sigma_cell (version A8, one read)", mean=float(unit.mean()), spread_over_outputs_share=float((unit.std(-1) / unit.mean(-1)).mean()),
                                             spread_over_positions_share=float(unit.mean(-1).std() / unit.mean(-1).mean()), logits_rms=float(zD.sub(zD.mean(-1, keepdim=True)).pow(2).mean().sqrt()),
                                             top_minus_second=dict(mean=float((zD.topk(2).values[:, 0] - zD.topk(2).values[:, 1]).mean()), median=float((zD.topk(2).values[:, 0] - zD.topk(2).values[:, 1]).median()))))
    for T in (0.25, 0.5, 0.7, 1.0, 1.5):
        for fil in ("no filter", "top-k 20, top-p 0.95"):
            key = "last T=%.2f %s" % (T, fil)
            if st.has(key):
                continue
            if late():
                raise Late()
            ref = pT(T)
            if fil != "no filter":
                M = filt(ref); ref = ref * M; ref /= ref.sum(-1, keepdim=True)
                zc = torch.where(M, zD, torch.full_like(zD, -1e4))
            else:
                M = None; zc = zD
            sub = slice(None, None, 4)
            s_eq = best(lambda s: float(kl(ref[sub], p_max(zc[sub], s, 161)).mean()), 0.2 * T, 5 * T)
            s_un = best(lambda s: float(kl(ref[sub], p_max(zc[sub], s * unit[sub], 161)).mean()), 0.2 * T / float(unit.mean()), 5 * T / float(unit.mean()))
            q_eq, q_un = p_max(zc, s_eq), p_max(zc, s_un * unit)
            r = dict(T=T, filter=fil, equal_noise=dict(sigma=s_eq, sigma_over_T=s_eq / T, **describe(ref, q_eq)), unit_noise=dict(sigma_cell=s_un, nominal_dB=float(GC.db_of_sigma(s_un)), mean_sigma=s_un * float(unit.mean()), **describe(ref, q_un)),
                     kept_outputs=float(M.sum(-1).double().mean()) if M is not None else 256.0)
            st.put(key, dict(r, **NET)); print(key, "sigma_eq %.3f KL %.4f; unit %.3f steps KL %.4f" % (s_eq, r["equal_noise"]["kl_ref_to_got"], s_un, r["unit_noise"]["kl_ref_to_got"]), flush=True)
    cs = GC.EM["versions"]["A8"]["cases"]
    for ps in (0.85, 0.4):
        lst = [(nm, [c["sigma_cell_steps"] for c in cs if c["friction_ps"] == ps and (c["source"] == src or (c["source"] == "reader8.py" and src in c["case"]))][0])
               for nm, src in (("cold arms", "cold_sizes"), ("hot arms", "hot"), ("published parts 0.2 fF", "0.2 fF"), ("published parts 0.5 fF", "0.5 fF"))]
        lst.append(("hot arms, kinetic noise (physics P2)", {0.85: 0.0278, 0.4: 0.0413}[ps]))
        for nm, s in lst:
            for rep, gain in (((1, 1.0), (4, 1.0), (16, 1.0), (1, 0.5), (1, 0.25)) if "published" not in nm else ((1, 1.0), (4, 1.0))):
                key = "unit as it is: %.2f ps, %s, reads averaged %d, clock size %.2f" % (ps, nm, rep, gain)
                if st.has(key):
                    continue
                if late():
                    raise Late()
                q = p_max(zD, s / math.sqrt(rep) / gain * unit)
                T = best(lambda T: float(kl(pT(T), q).mean()), 0.02, 20)
                st.put(key, dict(friction_ps=ps, sigma_cell=s, reads_averaged=rep, clock_size=gain, best_T=T, **describe(pT(T), q), argmax_kept=float(q.gather(-1, zD.argmax(-1, keepdim=True)).mean()), **NET))
                print(key, "best T %.3f" % T, flush=True)


def inside():
    ins = eng.names[:-1]
    lz = torch.log_softmax(zD, -1)
    cases_ = [("analogue %.0f dB" % db, lambda s, db=db: G.Analogue(GC.sigma_of_db(db), s, only=ins)) for db in (30, 25, 20, 15, 10)] + [("rate D16 p=%.0e" % p, lambda s, p=p: G.Reads(G.rate_pmf(p), "D16", s, only=ins)) for p in (1e-4, 1e-3, 1e-2)]
    for nm, make in cases_:
        key = "inside " + nm
        if st.has(key):
            continue
        if late():
            raise Late()
        t0 = time.time(); draws = 64; mean = torch.zeros_like(zD); top = torch.zeros_like(zD); single_ = []; half = [torch.zeros_like(zD), torch.zeros_like(zD)]; per = []
        for r in range(draws):
            y = fl(eng.forward(idx, make(GC.seed_of(key, r)))).double()
            q = torch.softmax(y, -1); mean += q / draws; half[r % 2] += 2 * q / draws; top.scatter_add_(-1, y.argmax(-1, keepdim=True), torch.full((nD, 1), 1.0 / draws, dtype=torch.float64, device=zD.device))
            if r < 20:
                T = best(lambda T: float(kl(q, torch.softmax(zD / T, -1)).mean()), 0.3, 6, 25)
                per.append(T); single_.append((float(kl(q, torch.softmax(zD, -1)).mean()), float(kl(q, torch.softmax(zD / T, -1)).mean())))
        T = best(lambda T: float(kl(mean, torch.softmax(zD / T, -1)).mean()), 0.3, 6)
        grid = torch.exp(torch.linspace(math.log(0.3), math.log(6), 200, dtype=torch.float64)); best_pos = torch.full((nD,), 1e9, dtype=torch.float64, device=zD.device)
        for tt in grid:
            best_pos = torch.minimum(best_pos, kl(mean, torch.softmax(zD / float(tt), -1)))
        Tm = best(lambda T: float(tv(top, torch.softmax(zD / T, -1)).mean()), 0.002, 6)
        g = torch.Generator(device=zD.device); g.manual_seed(3); pp = torch.softmax(zD / Tm, -1); cnt = torch.zeros_like(zD)
        cnt.scatter_add_(-1, torch.multinomial(pp, draws, True, generator=g), torch.full((nD, draws), 1.0 / draws, dtype=torch.float64, device=zD.device))
        st.put(key, dict(draws=draws, positions=nD, mean_distribution=dict(best_T=T, kl_at_T_1=float(kl(mean, torch.softmax(zD, -1)).mean()), kl_at_best_T=float(kl(mean, torch.softmax(zD / T, -1)).mean()), kl_at_best_T_of_every_position=float(best_pos.mean()),
                                                                     kl_between_halves_of_the_draws=float(kl(half[0] / half[0].sum(-1, keepdim=True), half[1] / half[1].sum(-1, keepdim=True)).mean())),
                         one_draw=dict(best_T=GC.stat(per), kl_at_T_1=GC.stat([a for a, b in single_]), kl_at_best_T=GC.stat([b for a, b in single_])),
                         largest_output=dict(best_T=Tm, tv_at_best_T=float(tv(top, torch.softmax(zD / Tm, -1)).mean()), tv_that_the_scatter_of_64_draws_gives=float(tv(cnt, pp).mean()), share_of_the_clean_top_token=float(top.gather(-1, zD.argmax(-1, keepdim=True)).mean())),
                         loss=dict(clean=float(-lz.gather(-1, tgD[:, None]).mean()), mean_distribution=float(-torch.log(mean.gather(-1, tgD[:, None])).mean()), at_best_T=float(-torch.log_softmax(zD / T, -1).gather(-1, tgD[:, None]).mean())),
                         seconds=round(time.time() - t0, 1), **NET))
        print(key, "best T %.3f" % T, flush=True)


# ------------------------------------------------------------------------------------------------ cases (d1_cases.py)
def cases(rest=False):
    cs = json.load(open(os.path.join(GC.CARD, "g_cases2.json"), encoding="utf-8"))["cases"]
    h2, h4 = slice(0, None, 2), slice(0, None, 4)
    zh2, zh4 = eng.forward(idx[h2]), eng.forward(idx[h4])
    bpt = sum(m.M * m.N // 32 for m in eng.m.values())
    # main: every reads and A8 case (the first sitting's list first, then the new ones), then the fixed cases of D16 and A8 that the
    # first sitting ran on its own network, and their kinetic twins; rest: all other fixed cases
    ran1 = ("D16 0.85 ps arms 0.5 % unequal, no trim", "D16 0.85 ps arms 2.0 % unequal, no trim", "D16 0.40 ps arms 2.0 % unequal, no trim", "D16 0.85 ps budget middle, no trim",
            "D16 0.85 ps budget middle, trimmed", "D16 0.85 ps code first, set U", "D16 0.40 ps code first, set U", "D16 0.85 ps code second, set U", "D16 0.40 ps code second, set U")
    main_fixed = [c for c in cs if c["kind"] == "fixed" and (c["id"] in ran1 or c.get("kinetic_of") in ran1 or (c["version"] == "A8" and not c.get("new")))]
    main = [c for c in cs if c["kind"] != "fixed" and not c.get("new")] + [c for c in cs if c["kind"] != "fixed" and c.get("new")] + main_fixed
    ids = {c["id"] for c in main}
    order = main if not rest else [c for c in cs if c["id"] not in ids]
    if rest == "reads":                  # part cases_reads (18:45): only the reads and A8 cases of the main list, no fixed errors
        order = [c for c in main if c["kind"] != "fixed"]
    if rest == "a8fixed":                # part cases_a8 (19:08): only the A8 cases with fixed errors of the main list (quick on the processor)
        order = [c for c in main if c["kind"] == "fixed" and c["version"] == "A8"]
    for c in order:
        key = "case " + c["id"]
        if st.has(key):
            continue
        if late():
            raise Late()
        ex = {k: v for k, v in c.items() if k not in ("table",)}
        if c["kind"] == "analogue":
            case(key, lambda s: G.Analogue(c["sigma_cell"], s), extra=ex, tap=True)
        elif c["kind"] == "reads":
            code, K, mode = G.VERSIONS[c["version"]]; form = G.CODES[code]["form"]
            pm = G.trim_pmf(G.normal_pmf(c["sigma_row"], 2.0 if mode == "parity" else 1.0), 1e-15)
            n = G.Reads(pm, c["version"], 0)
            reads = bpt * n.rows * n.slots * idx.numel() * 20
            if n.p < 1e-9:
                st.put(key, dict(not_run="rate below 1e-9: below the lowest rate of the sweep", reads=int(reads), expected_wrong_reads=n.p * reads, draws=20, positions=2048, **ex, **NET))
            elif n.p > 1e-1:
                st.put(key, dict(not_run="rate above 1e-1: above the sweep", d16_equivalent_rate=n.p * 16 / K if code == "SG1" else None, reads=int(reads), draws=20, positions=2048, **ex, **NET))
            else:
                case(key, lambda s: G.Reads(pm, c["version"], s), form=form, extra=dict(ex, expected_wrong_reads=n.p * reads), tap=True)
        else:
            if c["version"] == "A8":
                case(key, lambda s: G.Analogue(c["sigma_cell"], s, offsets=G.case_offsets(eng, c, s + 17)), extra=dict(ex, windows=8), ii=idx[h2], tt=tgt[h2], zz=zh2)
            else:
                case(key, lambda s: G.Fixed(G.case_offsets(eng, c, s + 17), c["version"], c["sigma_cell"], s), extra=dict(ex, windows=4), ii=idx[h4], tt=tgt[h4], zz=zh4)


try:
    if "base" in todo:
        put_once("base", base)
    if "rates" in todo:
        for p in (1e-9, 1e-8, 1e-7, 1e-6, 3e-6, 1e-5, 3e-5, 1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 1e-1):
            case("rate D16 p=%.0e" % p, lambda s: G.Reads(G.rate_pmf(p), "D16", s), extra=dict(version="D16", p=p), tap=p >= 1e-5)
        for p in (1e-6, 1e-5, 1e-4, 1e-3, 1e-2):
            case("rate A2 p=%.0e" % p, lambda s: G.Reads(G.rate_pmf(p), "A2", s), extra=dict(version="A2", p=p), tap=p >= 1e-5)
        for p in (1e-7, 1e-6, 1e-5, 1e-4, 1e-3):
            case("rate D1 p=%.0e" % p, lambda s: G.Reads(G.rate_pmf(p), "D1", s), form="q80", extra=dict(version="D1", p=p), tap=p >= 1e-5)
    if "analogue" in todo:
        for db in (5, 10, 15, 20, 25, 30, 35, 40, 42.5, 45, 50):
            s_ = GC.sigma_of_db(db)
            case("analogue %.1f dB" % db, lambda s: G.Analogue(s_, s), extra=dict(version="A8", nominal_dB=db, sigma_cell=s_), tap=True)
    if "pass" in todo:
        for v in ("D1", "D8", "D16", "D32", "A2"):
            p = GC.EM["versions"][v]["pass_rate"]
            case("pass line %s" % v, lambda s: G.Reads(G.rate_pmf(p), v, s), form=G.CODES[G.VERSIONS[v][0]]["form"], extra=dict(version=v, p=p), tap=True)
    if "layers" in todo:
        put_once("layers", layers)
    if "single" in todo:
        put_once("single", single)
    if "where" in todo:
        kinds = {k: ["b%d.%s" % (i, k) for i in range(eng.L)] for k in ("q", "k", "v", "o", "gate", "up", "down")}
        places = {"block %d" % i: ["b%d.%s" % (i, k) for k in kinds] for i in range(eng.L)}
        places.update({"all " + k: v for k, v in kinds.items()}); places["head"] = ["head"]; places["all but the head"] = eng.names[:-1]
        for nm, on in places.items():
            case("where D16 p=1e-03 " + nm, lambda s: G.Reads(G.rate_pmf(1e-3), "D16", s, only=on), extra=dict(version="D16", p=1e-3, only=nm))
            s_ = GC.sigma_of_db(25)
            case("where analogue 25 dB " + nm, lambda s: G.Analogue(s_, s, only=on), extra=dict(version="A8", nominal_dB=25, only=nm))
    if "last" in todo:
        last()
    if "inside" in todo:
        inside()
    if "floor64" in todo:               # the rounding floor of the pass: the same engine in 64-bit floats against 32-bit (added 18:15)
        def floor64():
            e64 = G.Engine(net, dtype=torch.float64); z64 = e64.forward(idx)
            c = G.compare(fl(z64).float(), fl(z0), tg)
            r = dict(what="the same pass in 64-bit floats against 32-bit (both on the card; 8-bit values as each computes them)", kl=float(c["kl"].mean()), kl_largest=float(c["kl"].max()), same_top=float(c["same"].mean()),
                     loss_64=float(c["loss0"].mean()), loss_32=float(c["loss1"].mean()), largest_logit_difference=float((fl(z64).float() - fl(z0)).abs().max()))
            if eng.tern:
                q64, _ = e64.quant(e64.norm("b0.n1", e64.emb[idx.reshape(-1).to(e64.dev)])); q32, _ = eng.quant(eng.norm("b0.n1", eng.emb[idx.reshape(-1).to(eng.dev)]))
                r["first_matrix_8bit_values_that_differ"] = int((q64.float() != q32).sum()); r["of"] = int(q32.numel())
            del e64
            return r
        put_once("float64 against float32", floor64)
    if "dead" in todo:                  # check finding B1: cells that read nothing (weight 0) or are stuck at a random trit, one pattern per draw
        for kind in ("dead", "stuck"):
            for sh in (1e-5, 1e-4, 1e-3, 1e-2):
                def mk(s, sh=sh, kind=kind):
                    g = torch.Generator(device=eng.dev); g.manual_seed(int(s) + 29); off = {}
                    for n_, m_ in eng.m.items():
                        hit = (torch.rand(m_.t.shape, generator=g, device=eng.dev) < sh).float()
                        if kind == "dead":
                            off[n_] = -m_.t * hit
                        else:
                            new = torch.randint(-1, 2, m_.t.shape, generator=g, device=eng.dev).float()
                            off[n_] = (new - m_.t) * hit
                    return G.Analogue(0.0, s, offsets=off)
                case("%s cells share=%.0e" % (kind, sh), mk, extra=dict(kind=kind, share=sh, what="cells that read 0 (dead) or a random trit (stuck), a new pattern in every draw; check finding B1"))
    if "cases_reads" in todo:
        cases(rest="reads")
    if "cases_a8" in todo:
        cases(rest="a8fixed")
    if "cases" in todo:
        cases()
    if "cases_rest" in todo:
        cases(rest=True)
    print("all parts done:", " ".join(todo), time.strftime("%H:%M:%S"), flush=True)
except Late:
    print("time limit of this job reached", time.strftime("%H:%M:%S"), flush=True)
