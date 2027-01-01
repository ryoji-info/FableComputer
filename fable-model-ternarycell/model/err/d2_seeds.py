# -*- coding: utf-8 -*-
"""d2_seeds.py: D2 of PLAN8.md, Section 7: can the errors of the reads serve as random seeds?
usage: d2_seeds.py <network> [part ...]     parts: last inside

(a) "last": only the last read (the output head) is noisy and the largest output is taken.  The distribution over the 256 bytes that
    this gives is computed by integration (no drawing): for independent normal noise of size sigma_m on output m
        P(i largest) = integral dv (1/sigma_i) phi((v - z_i)/sigma_i) product over j != i of Phi((v - z_j)/sigma_j).
    Gumbel noise of scale T would give softmax(z/T) exactly.  Compared are: the best equal normal noise for temperature 1, the noise
    that the unit itself gives (version A8: its size differs from output to output and from position to position), both without
    filters and with top-k 20 and top-p 0.95 (the sampling the whitepaper recommends).
(b) "inside": noise in all matrices but the head.  The mean output distribution over many draws is compared with softmax(z/T) at the
    best T; what is left over is reported.
Results: out\\d2_<network>.jsonl"""
import sys, time, math
import numpy as np
import common8 as C
import unitnet8 as U
import torch

net = sys.argv[1]; todo = sys.argv[2:] or ["last", "inside"]
eng = U.Engine(net); st = C.Store("d2_" + net)
parts, pos, idx, tgt = C.held()
z = eng.forward(idx)[:, C.FROM:].reshape(-1, 256).double(); tg = tgt[:, C.FROM:].reshape(-1)
n = len(z)


def p_max(z, sig, nodes=241, chunk=128):
    """probability that output i is the largest of z + sig * normal noise; z [n, 256], sig: number, [n, 1] or [n, 256]"""
    out = torch.zeros_like(z); sig = (sig * torch.ones_like(z)) if not torch.is_tensor(sig) else sig.expand_as(z).double()
    for a in range(0, len(z), chunk):
        zz, ss = z[a:a + chunk], sig[a:a + chunk]
        # the largest value lies between (largest lower end) and (largest upper end) of the outputs
        lo = (zz - 7.5 * ss).max(-1).values; hi = (zz + 7.5 * ss).max(-1).values
        v = lo[:, None] + (hi - lo)[:, None] * torch.linspace(0, 1, nodes, dtype=torch.float64)                 # [c, nodes]
        u = (v[:, :, None] - zz[:, None, :]) / ss[:, None, :]                                                    # [c, nodes, 256]
        lc = torch.special.log_ndtr(u); tot = lc.sum(-1, keepdim=True)
        f = torch.exp(tot - lc - 0.5 * u * u) / (math.sqrt(2 * math.pi) * ss[:, None, :])
        out[a:a + chunk] = f.sum(1) * ((hi - lo) / (nodes - 1))[:, None]
    return out


def filt(p, k=20, top=0.95):
    """top-k and top-p on the clean distribution (as llama.cpp and vLLM do it: smallest set whose sum reaches top-p) -> mask"""
    s, i = p.sort(-1, descending=True)
    keep = torch.zeros_like(p, dtype=torch.bool)
    cs = s.cumsum(-1) - s
    m = (cs < top) & (torch.arange(p.shape[-1]) < k)
    keep.scatter_(-1, i, m)
    return keep


def kl(a, b):
    return (torch.where(a > 0, a * (torch.log(a.clamp_min(1e-300)) - torch.log(b.clamp_min(1e-300))), torch.zeros_like(a))).sum(-1)


def tv(a, b):
    return 0.5 * (a - b).abs().sum(-1)


def best(f, lo, hi, it=40):
    """smallest value of a function of one positive number (golden section on the logarithm)"""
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
    """how close got is to ref: mean over the positions, and quantiles over the positions"""
    k, t = kl(ref, got), tv(ref, got)
    return dict(kl_ref_to_got=float(k.mean()), kl_got_to_ref=float(kl(got, ref).mean()), tv=float(t.mean()), tv_median=float(t.median()), tv_90=float(t.quantile(0.9)), tv_largest=float(t.max()),
                top_probability_ref=float(ref.gather(-1, z.argmax(-1, keepdim=True)).mean()), top_probability_got=float(got.gather(-1, z.argmax(-1, keepdim=True)).mean()),
                largest_difference_of_one_probability=float((ref - got).abs().max()),
                loss_ref=float(-torch.log(ref.gather(-1, tg[:, None])[:, 0].clamp_min(1e-300)).mean()), loss_got=float(-torch.log(got.gather(-1, tg[:, None])[:, 0].clamp_min(1e-300)).mean()),
                probability_ref_gives_to_what_got_never_gives=float(torch.where(got < 1e-6, ref, torch.zeros_like(ref)).sum(-1).mean()))


# the size of the noise that the unit's last read gives: standard deviation of every output for sigma_cell = 1 step
def head_std():
    keep = {}
    class Tap(U.Base):
        def __init__(s): super().__init__(0, ["head"])
        def add(s, name, m, q, d, y):
            keep["u"] = U.Analogue(1.0, 0).std(m, d); return y
    eng.forward(idx, Tap())
    return keep["u"].view(len(idx), -1, 256)[:, C.FROM:].reshape(-1, 256).double()


if "last" in todo:
    pT = lambda T: torch.softmax(z / T, -1)
    unit = head_std()
    # check of the integral by drawing
    if not st.has("check of the integral"):
        g = torch.Generator(); g.manual_seed(1); s = 1.2; q = p_max(z[:200], s); c = torch.zeros_like(q)
        for _ in range(400):
            c.scatter_add_(-1, (z[:200, None, :] + s * torch.randn((200, 50, 256), generator=g, dtype=torch.float64)).argmax(-1), torch.ones(200, 50, dtype=torch.float64))
        c /= 20000.0
        st.put("check of the integral", dict(sum_smallest=float(q.sum(-1).min()), sum_largest=float(q.sum(-1).max()), largest_difference_to_20000_draws=float((q - c).abs().max()), expected_scatter=0.5 / math.sqrt(20000), mean_tv=float(tv(q, c).mean())))
        print(st.d["check of the integral"], flush=True)
    if not st.has("unit head noise"):
        r = (unit.std(-1) / unit.mean(-1)); mpos = unit.mean(-1)
        st.put("unit head noise", dict(what="standard deviation of an output of the head per step of sigma_cell (version A8, one read)", mean=float(unit.mean()), spread_over_outputs_share=float(r.mean()), spread_over_positions_share=float(mpos.std() / mpos.mean()),
               logits_rms=float(z.sub(z.mean(-1, keepdim=True)).pow(2).mean().sqrt()), top_minus_second=dict(mean=float((z.topk(2).values[:, 0] - z.topk(2).values[:, 1]).mean()), median=float((z.topk(2).values[:, 0] - z.topk(2).values[:, 1]).median()))))
        print(st.d["unit head noise"], flush=True)
    for T in (0.25, 0.5, 0.7, 1.0, 1.5):
        for fil in ("no filter", "top-k 20, top-p 0.95"):
            key = "last T=%.2f %s" % (T, fil)
            if st.has(key):
                continue
            ref = pT(T)
            if fil != "no filter":
                M = filt(ref); ref = ref * M; ref /= ref.sum(-1, keepdim=True)
                cut = lambda zz: torch.where(M, zz, torch.full_like(zz, -1e4))          # outputs outside the set cannot win
            else:
                M = None; cut = lambda zz: zz
            sub = slice(None, None, 4)                                                       # the search uses every fourth position
            zc = cut(z)
            s_eq = best(lambda s: float(kl(ref[sub], p_max(zc[sub], s, 161)).mean()), 0.2 * T, 5 * T)
            s_un = best(lambda s: float(kl(ref[sub], p_max(zc[sub], s * unit[sub], 161)).mean()), 0.2 * T / float(unit.mean()), 5 * T / float(unit.mean()))
            q_eq, q_un = p_max(zc, s_eq), p_max(zc, s_un * unit)
            r = dict(T=T, filter=fil, equal_noise=dict(sigma=s_eq, sigma_over_T=s_eq / T, **describe(ref, q_eq)), unit_noise=dict(sigma_cell=s_un, nominal_dB=float(C.db_of_sigma(s_un)), mean_sigma=s_un * float(unit.mean()), **describe(ref, q_un)),
                     kept_outputs=float(M.sum(-1).double().mean()) if M is not None else 256.0)
            st.put(key, r); print(key, r, flush=True)
    # the other way round: the unit's own noise as it is; which temperature fits best, and how good is the fit
    cs = C.EM["versions"]["A8"]["cases"]
    for ps in (0.85, 0.4):
        for nm, src in (("cold arms", "cold_sizes"), ("hot arms", "hot"), ("published parts 0.2 fF", "0.2 fF"), ("published parts 0.5 fF", "0.5 fF")):
            s = [c["sigma_cell_steps"] for c in cs if c["friction_ps"] == ps and (c["source"] == src or (c["source"] == "reader8.py" and src in c["case"]))][0]
            for rep, gain in (((1, 1.0), (4, 1.0), (16, 1.0), (1, 0.5), (1, 0.25)) if "published" not in nm else ((1, 1.0), (4, 1.0))):
                key = "unit as it is: %.2f ps, %s, reads averaged %d, clock size %.2f" % (ps, nm, rep, gain)
                if st.has(key):
                    continue
                q = p_max(z, s / math.sqrt(rep) / gain * unit)
                T = best(lambda T: float(kl(pT(T), q).mean()), 0.02, 20)
                st.put(key, dict(friction_ps=ps, sigma_cell=s, reads_averaged=rep, clock_size=gain, best_T=T, **describe(pT(T), q), argmax_kept=float(q.gather(-1, z.argmax(-1, keepdim=True)).mean())))
                print(key, st.d[key], flush=True)

if "inside" in todo:
    inside = eng.names[:-1]
    lz = torch.log_softmax(z, -1)
    cases = [("analogue %.0f dB" % db, lambda s, db=db: U.Analogue(C.sigma_of_db(db), s, only=inside)) for db in (30, 25, 20, 15, 10)] + [("rate D16 p=%.0e" % p, lambda s, p=p: U.Reads(U.rate_pmf(p), "D16", s, only=inside)) for p in (1e-4, 1e-3, 1e-2)]
    for nm, make in cases:
        key = "inside " + nm
        if st.has(key):
            continue
        t0 = time.time(); draws = int(__import__("os").environ.get("ERR_DRAWS64", 64)); mean = torch.zeros_like(z); top = torch.zeros_like(z); single = []; half = [torch.zeros_like(z), torch.zeros_like(z)]; per = []
        for r in range(draws):
            y = eng.forward(idx, make(C.seed_of(key, r)))[:, C.FROM:].reshape(-1, 256).double()
            q = torch.softmax(y, -1); mean += q / draws; half[r % 2] += 2 * q / draws; top.scatter_add_(-1, y.argmax(-1, keepdim=True), torch.full((n, 1), 1.0 / draws, dtype=torch.float64))
            if r < min(20, draws):
                T = best(lambda T: float(kl(q, torch.softmax(z / T, -1)).mean()), 0.3, 6, 25)
                per.append(T); single.append((float(kl(q, torch.softmax(z, -1)).mean()), float(kl(q, torch.softmax(z / T, -1)).mean())))
        T = best(lambda T: float(kl(mean, torch.softmax(z / T, -1)).mean()), 0.3, 6)
        # the most generous fit: a temperature of its own for every position
        grid = torch.exp(torch.linspace(math.log(0.3), math.log(6), 200, dtype=torch.float64)); best_pos = torch.full((n,), 1e9, dtype=torch.float64)
        for tt in grid:
            best_pos = torch.minimum(best_pos, kl(mean, torch.softmax(z / tt, -1)))
        # taking the largest output under noise inside, as a sampler: best temperature
        Tm = best(lambda T: float(tv(top, torch.softmax(z / T, -1)).mean()), 0.002, 6)
        # what 64 draws of a true temperature sampler would leave as total variation (scatter of the count)
        g = torch.Generator(); g.manual_seed(3); pp = torch.softmax(z / Tm, -1); cnt = torch.zeros_like(z); cnt.scatter_add_(-1, torch.multinomial(pp, draws, True, generator=g), torch.full((n, draws), 1.0 / draws, dtype=torch.float64))
        st.put(key, dict(draws=draws, positions=n, mean_distribution=dict(best_T=T, kl_at_T_1=float(kl(mean, torch.softmax(z, -1)).mean()), kl_at_best_T=float(kl(mean, torch.softmax(z / T, -1)).mean()), kl_at_best_T_of_every_position=float(best_pos.mean()), kl_between_halves_of_the_draws=float(kl(half[0] / half[0].sum(-1, keepdim=True), half[1] / half[1].sum(-1, keepdim=True)).mean())),
                         one_draw=dict(best_T=C.stat(per), kl_at_T_1=C.stat([a for a, b in single]), kl_at_best_T=C.stat([b for a, b in single])),
                         largest_output=dict(best_T=Tm, tv_at_best_T=float(tv(top, torch.softmax(z / Tm, -1)).mean()), tv_that_the_scatter_of_64_draws_gives=float(tv(cnt, pp).mean()), share_of_the_clean_top_token=float(top.gather(-1, z.argmax(-1, keepdim=True)).mean())),
                         loss=dict(clean=float(-lz.gather(-1, tg[:, None]).mean()), mean_distribution=float(-torch.log(mean.gather(-1, tg[:, None])).mean()), at_best_T=float(-torch.log_softmax(z / T, -1).gather(-1, tg[:, None]).mean())), seconds=round(time.time() - t0, 1)))
        print(key, st.d[key], flush=True)
print("done", time.strftime("%H:%M:%S"))
