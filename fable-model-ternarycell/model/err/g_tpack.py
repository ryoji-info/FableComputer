# -*- coding: utf-8 -*-
"""g_tpack.py: test of a packed network of this sitting: the engine on the packed file (g_engine.py, float32) against the training form
(net8.Net with the kept state, eval mode) on the 16 test windows, as the first sitting's t_engine8.py test "packed network against the
training form" (limit there: mean KL 1e-4; the packing rounds scales and embedding to 16 bits).
usage: PY_VENV -B -X utf8 g_tpack.py <tag> [name]      -> card\\tpack_<name>.json      (processor or card)
Label: a small ternary network (one program)."""
import os
_th = os.environ.get("ERR_THREADS", "2")              # 1 while a card job of this lane runs beside it
os.environ["OMP_NUM_THREADS"] = _th; os.environ["MKL_NUM_THREADS"] = _th; os.environ["OPENBLAS_NUM_THREADS"] = _th
import sys, json, time
import torch
import net8
import g_common as GC
import g_engine as G

torch.set_num_threads(int(_th))
tag = sys.argv[1]; name = sys.argv[2] if len(sys.argv) > 2 else tag
ck = torch.load(os.path.join(GC.CARD, "ck", tag + "_best.pt"), weights_only=False, map_location="cpu")
c = ck["cfg"]
net = net8.Net(c["D"], c["L"], c["H"], c["FF"], c["ctx"], bool(c["ternary"])).to(G.DEV)
net.load_state_dict(ck["net"]); net.eval()
parts, pos, idx, tgt = GC.held()
with torch.no_grad():
    za = net(idx.to(G.DEV)).float()
eng = G.Engine(name); zb = eng.forward(idx)
fl = lambda z: z[:, GC.FROM:].reshape(-1, 256)
r = G.compare(fl(za), fl(zb), tgt[:, GC.FROM:].reshape(-1))
o = dict(tag=tag, packed=name, kept_step=ck["step"], mean_kl=float(r["kl"].mean()), largest_kl=float(r["kl"].max()), same_top=float(r["same"].mean()), loss_training_form=float(r["loss0"].mean()), loss_engine=float(r["loss1"].mean()),
         largest_logit_difference=float((fl(za) - fl(zb)).abs().max()), limit_mean_kl=1e-4, passed=bool(float(r["kl"].mean()) < 1e-4), device=G.device_note(), time=time.strftime("%Y-%m-%d %H:%M:%S"))
json.dump(o, open(os.path.join(GC.CARD, "tpack_%s.json" % name), "w", encoding="utf-8"), indent=1)
print(json.dumps(o))
