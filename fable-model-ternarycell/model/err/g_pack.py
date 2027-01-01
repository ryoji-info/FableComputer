# -*- coding: utf-8 -*-
"""g_pack.py: packs the kept state of a network trained by g_train.py into the layout of the first sitting's pack8.py.
usage: PY_VENV -B -X utf8 g_pack.py <tag> [name] [which]      card\\ck\\<tag>_best.pt (which = best, default) or card\\ck\\<tag>.pt (which = last)
       -> card\\net\\<name>.npz     (layout: pack8.py; trits five to a byte, 16-bit scales, 16-bit embedding; 16-bit weights for full precision)
Runs on the processor (no card needed)."""
import os
os.environ["OMP_NUM_THREADS"] = "2"; os.environ["MKL_NUM_THREADS"] = "2"; os.environ["OPENBLAS_NUM_THREADS"] = "2"
import sys, json, hashlib
import numpy as np
import torch
import net8, pack8

HERE = os.path.dirname(os.path.abspath(__file__)); CARD = os.path.join(HERE, "card")
torch.set_num_threads(2)
tag = sys.argv[1]; name = sys.argv[2] if len(sys.argv) > 2 else tag; which = sys.argv[3] if len(sys.argv) > 3 else "best"
src = os.path.join(CARD, "ck", tag + ("_best.pt" if which == "best" else ".pt"))
ck = torch.load(src, weights_only=False, map_location="cpu")
c = ck["cfg"]
summ = json.load(open(os.path.join(CARD, tag + "_train.json"), encoding="utf-8")) if os.path.exists(os.path.join(CARD, tag + "_train.json")) else {}
net = net8.Net(c["D"], c["L"], c["H"], c["FF"], c["ctx"], bool(c["ternary"]))
net.load_state_dict(ck["net"])
info = dict(c, tag=tag, kept=which, steps_done=ck["step"], selection_loss=ck.get("selection_loss"), steps_of_the_run=summ.get("steps_done"), minutes=summ.get("minutes_on_the_card"), done=summ.get("done"),
            trained_on="graphics card (NVIDIA graphics processor), PY_VENV, torch %s" % torch.__version__)
d = dict(cfg=np.array(json.dumps(info)), emb=net.emb.detach().numpy().astype(np.float16))
for i, b in enumerate(net.blocks):
    d["g:b%d.n1" % i], d["g:b%d.n2" % i] = b.n1.g.detach().numpy(), b.n2.g.detach().numpy()
d["g:nf"] = net.nf.g.detach().numpy()
zero, tot = 0, 0
for n, l in net.lins():
    w = l.w.detach()
    if c["ternary"]:
        t, s = net8.ternarise(w)
        t = t.view_as(w).numpy().astype(np.int8)
        d["t:" + n], d["s:" + n] = pack8.pack_trits(t), s.squeeze(-1).numpy().astype(np.float16)
        d["shape:" + n] = np.array(w.shape, dtype=np.int32)
        assert (pack8.unpack_trits(d["t:" + n], tuple(w.shape)) == t).all()
        zero += int((t == 0).sum()); tot += t.size
    else:
        d["w:" + n] = w.numpy().astype(np.float16)
os.makedirs(os.path.join(CARD, "net"), exist_ok=True)
p = os.path.join(CARD, "net", name + ".npz")
np.savez_compressed(p, **d)
h = hashlib.sha256(open(p, "rb").read()).hexdigest()
print(p, os.path.getsize(p), "bytes, sha256", h, ("share of zero weights %.4f of %d" % (zero / tot, tot)) if tot else "full precision", "kept step", ck["step"])
json.dump(dict(file=os.path.relpath(p, HERE), bytes=os.path.getsize(p), sha256=h, tag=tag, kept=which, step=ck["step"], selection_loss=ck.get("selection_loss"), zero_share=(zero / tot) if tot else None, ternary_weights=tot,
               parameters=int(sum(v.numel() for v in net.parameters()))), open(os.path.join(CARD, "net", name + "_pack.json"), "w", encoding="utf-8"), indent=1)
