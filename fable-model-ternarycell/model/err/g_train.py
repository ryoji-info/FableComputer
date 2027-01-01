# -*- coding: utf-8 -*-
"""g_train.py: trains a small network of lane err on the graphics card, in jobs of a few minutes (second sitting, G2 and D3 (d)).

usage: with_gpu.py err_train PY_VENV -B -X utf8 g_train.py <tag> key=value ...      (keys: DEF below)
The recipe is the first sitting's (train8.py): the same text (the published Parts as bytes, the last tenth of each held out), the
same network form (net8.py: ternary matrices in groups of 128 with one scale each, straight-through training; inputs of every ternary
matrix as 8-bit values in blocks of 32 with one scale per block), AdamW (betas 0.9, 0.95), 100 warm-up steps, cosine to 5 %, dropout
0.1, weight decay 0.05 on the matrices, gradient clipping at 1, batches of 16 windows of 256 bytes drawn as train8.py draws them.
New here, because the text is small for larger networks:
  * every `look` steps the loss is taken on a SELECTION set: all windows of 257 bytes of the held-out tenths that do not overlap the 16
    windows on which the tests are scored (common8.held); the state with the lowest selection loss is kept (card\\ck\\<tag>_best.pt).
    The loss on the 16 test windows (positions 128 ... 255) is written into the log for information only; it chooses nothing.
  * a job stops after `minutes` and stores everything (card\\ck\\<tag>.pt); the same command goes on from there.  `total_minutes`
    bounds the whole training (time on the card).
Writes card\\<tag>.log and card\\<tag>_train.json.  Label: a small ternary network (one program)."""
import os
os.environ["OMP_NUM_THREADS"] = "2"; os.environ["MKL_NUM_THREADS"] = "2"; os.environ["OPENBLAS_NUM_THREADS"] = "2"
import sys, time, json, math
import numpy as np
import torch
import net8, data8

torch.set_num_threads(2)
HERE = os.path.dirname(os.path.abspath(__file__)); CARD = os.path.join(HERE, "card")
DEF = dict(D=256, L=4, H=4, FF=512, ctx=256, B=16, T=256, ternary=1, steps=3300, lr=3e-3, lr_end=0.05, warm=100, wd=0.05, drop=0.1, seed=1,
           minutes=7.0, total_minutes=45.0, look=100, init="", noise="", level=0.0, nseed=77, sel_every=1)


def main():
    tag = sys.argv[1]
    c = dict(DEF)
    for a in sys.argv[2:]:
        k, v = a.split("=", 1)
        c[k] = type(DEF[k])(float(v)) if isinstance(DEF[k], (int, float)) else v
    dev = os.environ.get("ERR_DEVICE", "cuda")
    os.makedirs(os.path.join(CARD, "ck"), exist_ok=True)
    ck, best_p, log = os.path.join(CARD, "ck", tag + ".pt"), os.path.join(CARD, "ck", tag + "_best.pt"), os.path.join(CARD, tag + ".log")
    summ = os.path.join(CARD, tag + "_train.json")
    t_job = time.time()
    torch.manual_seed(c["seed"])
    parts = data8.load()
    tr = [torch.from_numpy(p["train"].astype(np.int64)).to(dev) for p in parts]
    ln = np.array([len(t) - c["T"] - 1 for t in tr], dtype=np.float64)
    rng = np.random.default_rng([20261227, c["seed"]])
    # the test windows (common8.held: two per Part) and the selection windows (all others that do not overlap them)
    test = data8.windows(parts, c["T"], 2)
    allw = data8.windows(parts, c["T"], 100000)
    sel = [(i, s) for i, s in allw if all(not (i == j and abs(s - u) <= c["T"]) for j, u in test)][::max(1, c["sel_every"])]
    held_sel = torch.from_numpy(data8.fetch(parts, sel, c["T"])).to(dev)
    held_test = torch.from_numpy(data8.fetch(parts, test, c["T"])).to(dev)
    net = net8.Net(c["D"], c["L"], c["H"], c["FF"], c["ctx"], bool(c["ternary"]), c["drop"])
    if c["init"]:
        p = c["init"]
        src = os.path.join(CARD, "ck", p + "_best.pt") if os.path.exists(os.path.join(CARD, "ck", p + "_best.pt")) else os.path.join(HERE, "ck", p + ".pt")
        net.load_state_dict(torch.load(src, weights_only=False, map_location="cpu")["net"])
        c["init_file"] = os.path.relpath(src, HERE)
    net = net.to(dev)
    if c["noise"]:
        import g_noise
        g_noise.switch_on(net, c["noise"], c["level"], c["nseed"])
    mats = [l.w for _, l in net.lins()]
    ids = {id(p) for p in mats}
    rest = [p for p in net.parameters() if id(p) not in ids]
    opt = torch.optim.AdamW([dict(params=mats, weight_decay=c["wd"]), dict(params=rest, weight_decay=0.0)], lr=c["lr"], betas=(0.9, 0.95), fused=True)
    base = [g["lr"] for g in opt.param_groups]
    step, spent, best, hist = 0, 0.0, dict(loss=1e9, step=None), []
    if os.path.exists(ck):
        s = torch.load(ck, weights_only=False, map_location="cpu")
        if s.get("done"):
            print("already finished:", tag); return
        net.load_state_dict(s["net"]); opt.load_state_dict(s["opt"])
        step, spent, rng, best, hist = s["step"], s["spent"], s["rng"], s["best"], s["hist"]
        torch.set_rng_state(s["torch_rng"])
        if dev == "cuda":
            torch.cuda.set_rng_state(s["cuda_rng"])
    lf = open(log, "a", encoding="utf-8")

    def say(t):
        print(t, flush=True); lf.write(t + "\n"); lf.flush()

    def factor(i):
        if i < c["warm"]:
            return (i + 1) / c["warm"]
        x = (i - c["warm"]) / max(1, c["steps"] - c["warm"])
        return c["lr_end"] + (1 - c["lr_end"]) * 0.5 * (1 + math.cos(math.pi * min(1, x)))

    @torch.no_grad()
    def losses():
        net.eval(); saved = [l.noise for _, l in net.lins()]
        for _, l in net.lins():
            l.noise = None
        a = []
        for h in held_sel.split(32):
            z = net(h[:, :-1])
            a.append(torch.nn.functional.cross_entropy(z.reshape(-1, 256), h[:, 1:].reshape(-1), reduction="sum").item())
        ls = sum(a) / (held_sel.shape[0] * c["T"])
        z = net(held_test[:, :-1])[:, 128:]
        lt = torch.nn.functional.cross_entropy(z.reshape(-1, 256), held_test[:, 129:].reshape(-1)).item()
        for (_, l), f in zip(net.lins(), saved):
            l.noise = f
        net.train()
        return ls, lt

    npar = sum(p.numel() for p in net.parameters())
    say("%s start %s step %d: %s; torch %s, python %s, device %s, parameters %d, selection windows %d (%d bytes), test windows %d" % (
        tag, time.strftime("%H:%M:%S"), step, json.dumps(c), torch.__version__, sys.version.split()[0], (torch.cuda.get_device_name(0) if dev == "cuda" else "processor"), npar, len(sel), len(sel) * c["T"], len(test)))
    t0 = time.time(); acc = []
    net.train()

    def save(done):
        torch.save(dict(net=net.state_dict(), opt=opt.state_dict(), step=step, spent=spent + time.time() - t0, rng=rng, torch_rng=torch.get_rng_state(), cuda_rng=torch.cuda.get_rng_state() if dev == "cuda" else None,
                        cfg=c, done=done, best=best, hist=hist), ck + ".tmp")
        os.replace(ck + ".tmp", ck)
        json.dump(dict(tag=tag, cfg=c, parameters=npar, steps_done=step, minutes_on_the_card=(spent + time.time() - t0) / 60, done=done, best=best, looks=hist, selection_windows=len(sel), selection_bytes=len(sel) * c["T"],
                       time=time.strftime("%Y-%m-%d %H:%M:%S"), torch=torch.__version__, device=(torch.cuda.get_device_name(0) if dev == "cuda" else "processor")), open(summ, "w", encoding="utf-8"), indent=1)

    stopped = None
    while step < c["steps"]:
        f = factor(step)
        for g, l in zip(opt.param_groups, base):
            g["lr"] = l * f
        w = rng.choice(len(tr), size=c["B"], p=ln / ln.sum())
        a = [int(rng.integers(0, int(ln[i]) + 1)) for i in w]
        x = torch.stack([tr[i][s:s + c["T"] + 1] for i, s in zip(w, a)])
        _, loss = net(x[:, :-1], x[:, 1:])
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0)
        opt.step(); opt.zero_grad(set_to_none=True)
        step += 1; acc.append(loss.detach())
        if step % c["look"] == 0 or step == c["steps"]:
            ls, lt = losses()
            el = spent + time.time() - t0
            tl = float(torch.stack(acc).mean().item()) if acc else float("nan")
            hist.append(dict(step=step, lr_factor=f, train=tl, selection=ls, test_positions=lt, minutes=el / 60))
            mark = ""
            if ls < best["loss"]:
                best = dict(loss=ls, step=step, test_positions=lt, minutes=el / 60)
                torch.save(dict(net=net.state_dict(), cfg=c, step=step, selection_loss=ls), best_p + ".tmp"); os.replace(best_p + ".tmp", best_p); mark = "  * best"
            say("%s step %5d  lr x%.3f  train %.4f  selection %.4f  test positions %.4f  %.2f min  %.3f s/step%s" % (tag, step, f, tl, ls, lt, el / 60, el / step, mark)); acc = []
        if (spent + time.time() - t0) / 60 > c["total_minutes"]:
            stopped = "total"; break
        if (time.time() - t_job) / 60 > c["minutes"]:
            stopped = "job"; break
    if stopped == "job":
        save(False); say("%s paused at step %d after %.1f min of this job (%s)" % (tag, step, (time.time() - t_job) / 60, time.strftime("%H:%M:%S")))
        return
    save(True)
    say("%s end %s at step %d after %.1f min on the card%s; best selection loss %.4f at step %s" % (tag, time.strftime("%H:%M:%S"), step, (spent + time.time() - t0) / 60, " (stopped by total_minutes)" if stopped else "", best["loss"], best["step"]))


if __name__ == "__main__":
    main()
