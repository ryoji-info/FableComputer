# -*- coding: utf-8 -*-
"""ref8.py: numbers for the checker (lane check) to compare a rebuilt forward pass with; written to out\\reference8_<network>.json.
usage: ref8.py <network>
 - loss on the 2,048 scored positions (positions 128 ... 255 of the 16 windows of net\\positions8.json)
 - the first 8 logits at positions 128, 129 and 255 of window 0, and the top byte of every scored position of window 0
 - block sums: the whole-number block sums U of matrix b0.q for position 128 of window 0, outputs 0 ... 3 (odd form)
 - one wrong read placed by hand (no random numbers): version D16 (sign input, parity), window 0, position 200, matrix b0.v, output 17,
   block 3, slot 7 (place 2^7), up by one valid spacing (two counts): U[b0.v, 17, block 3] += 2 * 2^7 = 256 (in units of d of the odd
   form); the KL from the clean output at positions 200 ... 255 of window 0 and their sum
 - the same with the wrong read in slot 0 (U += 2)"""
import os, sys, json
import numpy as np
import common8 as C
import unitnet8 as U
import torch

net = sys.argv[1]
eng = U.Engine(net); parts, pos, idx, tgt = C.held()
z = eng.forward(idx)
lp = torch.log_softmax(z.double(), -1)
loss = float(-lp[:, C.FROM:].gather(-1, tgt[:, C.FROM:, None]).mean())
out = dict(network=net, made_by="lane err, ref8.py", loss_scored_positions_nats_per_byte=loss, scored_positions=int(tgt[:, C.FROM:].numel()),
           logits_window0={str(p): [float(v) for v in z[0, p, :8]] for p in (128, 129, 255)}, top_bytes_window0=[int(v) for v in z[0, C.FROM:].argmax(-1)])
if eng.tern:
    tap = {}
    class Keep(U.Base):
        def __init__(s): super().__init__(0, ["b0.q"])
        def add(s, name, m, q, d, y):
            tap["q"], tap["d"] = q.clone(), d.clone(); return y
    eng.forward(idx[:1], Keep())
    q = tap["q"][128].numpy().astype(np.int64); t = eng.m["b0.q"].t.numpy().astype(np.int64)
    out["block_sums_b0q_window0_position128_outputs0to3"] = (t[:4].reshape(4, -1, 32) * q.reshape(-1, 32)[None]).sum(-1).tolist()
    out["block_scales_b0q_window0_position128"] = [float(v) for v in tap["d"][128]]

    class One(U.Base):
        def __init__(s, slot): super().__init__(0, ["b0.v"]); s.slot = slot
        def add(s, name, m, q, d, y):
            y = y.clone(); i = 200; o = 17; b = 3
            y[i, o] += 2.0 * 2 ** s.slot * d[i, b] * m.s[o, b // 4]; return y
    for slot in (7, 0):
        z1 = eng.forward(idx[:1], One(slot))
        c = U.compare(z[0, 200:], z1[0, 200:])
        out["one_wrong_read_slot_%d" % slot] = dict(what="window 0, position 200, b0.v, output 17, block 3, slot %d, U += %d" % (slot, 2 * 2 ** slot), kl_positions_200_to_255=[float(v) for v in c["kl"]], kl_sum=float(c["kl"].sum()), top_bytes_changed=int((1 - c["same"]).sum()))
json.dump(out, open(os.path.join(C.HERE, "out", "reference8_%s.json" % net), "w", encoding="utf-8"), indent=1)
print(json.dumps({k: v for k, v in out.items() if k in ("loss_scored_positions_nats_per_byte",)}), {k: (v["kl_sum"], v["top_bytes_changed"]) for k, v in out.items() if k.startswith("one_wrong")})
