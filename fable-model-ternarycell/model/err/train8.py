# -*- coding: utf-8 -*-
"""train8.py: trains the small network (ternary, or full precision with the same shape) on the published Parts.
usage: PY_SYS -B -X utf8 train8.py <tag> key=value ...      keys: see DEF below
Writes out\\<tag>.log (one line per look) and ck\\<tag>.pt (latent weights; every 5 minutes and at the end).
The schedule is fixed by the number of steps before the run starts; the held-out loss is written down but chooses nothing.
A run that was cut off goes on from its checkpoint (same optimiser state and step)."""
import os, sys, time, json, math
import numpy as np
import net8, data8
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
DEF = dict(D=256, L=4, H=4, FF=512, ctx=256, B=16, T=256, ternary=1, steps=300, lr=2e-3, lr_end=0.05, warm=100, wd=0.05, drop=0.05, opt="adamw", mlr=0.02, seed=1, threads=3,
           minutes=1e9, look=100, init="", noise="", level=0.0, nseed=77)


def main():
    tag = sys.argv[1]
    c = dict(DEF)
    for a in sys.argv[2:]:
        k, v = a.split("=", 1)
        c[k] = type(DEF[k])(float(v)) if isinstance(DEF[k], (int, float)) else v
    torch.set_num_threads(c["threads"])
    torch.manual_seed(c["seed"])
    os.makedirs(os.path.join(HERE, "ck"), exist_ok=True); os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    ck, log = os.path.join(HERE, "ck", tag + ".pt"), os.path.join(HERE, "out", tag + ".log")
    parts = data8.load()
    tr = [torch.from_numpy(p["train"].astype(np.int64)) for p in parts]
    ln = np.array([len(t) - c["T"] - 1 for t in tr], dtype=np.float64)
    rng = np.random.default_rng([20261227, c["seed"]])
    held = torch.from_numpy(data8.fetch(parts, data8.windows(parts, c["T"], 4), c["T"]))
    net = net8.Net(c["D"], c["L"], c["H"], c["FF"], c["ctx"], bool(c["ternary"]), c["drop"])
    if c["init"]:
        net.load_state_dict(torch.load(os.path.join(HERE, "ck", c["init"] + ".pt"), weights_only=False)["net"])
    if c["noise"]:
        import noise8
        noise8.switch_on(net, c["noise"], c["level"], c["nseed"])
    mats = [l.w for _, l in net.lins()]
    ids = {id(p) for p in mats}
    rest = [p for p in net.parameters() if id(p) not in ids]
    if c["opt"] == "muon":
        opts = [net8.Muon(mats, lr=c["mlr"], weight_decay=c["wd"]), torch.optim.AdamW(rest, lr=c["lr"], weight_decay=0.0, betas=(0.9, 0.95), fused=True)]
    else:
        opts = [torch.optim.AdamW([dict(params=mats, weight_decay=c["wd"]), dict(params=rest, weight_decay=0.0)], lr=c["lr"], betas=(0.9, 0.95), fused=True)]
    base = [[g["lr"] for g in o.param_groups] for o in opts]
    step, spent = 0, 0.0
    if os.path.exists(ck):
        s = torch.load(ck, weights_only=False)
        if s.get("done"):
            print("already finished:", tag); return
        net.load_state_dict(s["net"]); [o.load_state_dict(q) for o, q in zip(opts, s["opt"])]
        step, spent, rng = s["step"], s["spent"], s["rng"]; torch.set_rng_state(s["torch_rng"])
    lf = open(log, "a", encoding="utf-8")

    def say(t):
        print(t, flush=True); lf.write(t + "\n"); lf.flush()

    def factor(i):
        if i < c["warm"]:
            return (i + 1) / c["warm"]
        x = (i - c["warm"]) / max(1, c["steps"] - c["warm"])
        return c["lr_end"] + (1 - c["lr_end"]) * 0.5 * (1 + math.cos(math.pi * min(1, x)))

    def held_loss():
        net.eval(); saved = [l.noise for _, l in net.lins()]
        for _, l in net.lins():
            l.noise = None
        with torch.no_grad():
            r = float(np.mean([float(net(h[:, :-1], h[:, 1:])[1]) for h in held.split(16)]))
        for (_, l), f in zip(net.lins(), saved):
            l.noise = f
        net.train()
        return r

    say("%s start %s step %d: %s; torch %s, python %s, parameters %d" % (tag, time.strftime("%H:%M:%S"), step, json.dumps(c), torch.__version__, sys.version.split()[0], sum(p.numel() for p in net.parameters())))
    t0 = time.time(); saved_at = t0; acc = []
    net.train()

    def save(done):
        torch.save(dict(net=net.state_dict(), opt=[o.state_dict() for o in opts], step=step, spent=spent + time.time() - t0, rng=rng, torch_rng=torch.get_rng_state(), cfg=c, done=done), ck + ".tmp")
        os.replace(ck + ".tmp", ck)

    while step < c["steps"]:
        f = factor(step)
        for o, b in zip(opts, base):
            for g, l in zip(o.param_groups, b):
                g["lr"] = l * f
        w = rng.choice(len(tr), size=c["B"], p=ln / ln.sum())
        a = [int(rng.integers(0, int(ln[i]) + 1)) for i in w]
        x = torch.stack([tr[i][s:s + c["T"] + 1] for i, s in zip(w, a)])
        _, loss = net(x[:, :-1], x[:, 1:])
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0)
        for o in opts:
            o.step(); o.zero_grad(set_to_none=True)
        step += 1; acc.append(float(loss))
        if step % c["look"] == 0 or step == c["steps"]:
            el = spent + time.time() - t0
            say("%s step %5d  lr x%.3f  train %.4f  held-out %.4f  %.1f min  %.2f s/step" % (tag, step, f, np.mean(acc), held_loss(), el / 60, el / step)); acc = []
        if time.time() - saved_at > 300:
            save(False); saved_at = time.time()
        if (spent + time.time() - t0) / 60 > c["minutes"]:
            say("%s stopped by the time limit" % tag); break
    save(True)
    say("%s end %s after %.1f min" % (tag, time.strftime("%H:%M:%S"), (spent + time.time() - t0) / 60))


if __name__ == "__main__":
    main()
