# -*- coding: utf-8 -*-
"""pack8.py: turns a checkpoint of train8.py into the packed network that every test uses.
usage: PY_SYS -B -X utf8 pack8.py <tag> [name]     ck\\<tag>.pt -> net\\<name>.npz

Layout of net\\<name>.npz (numpy arrays; read them with unpack() below or by hand):
  cfg            json text: D, L, H, FF, ctx, ternary, training settings
  emb            float16 [256, D]
  g:<norm>       float32 [D]          the gains of the norms b<i>.n1, b<i>.n2, nf
  t:<matrix>     uint8                trits t + 1 (0, 1, 2) of the matrix [M, N], row after row, five to a byte, first trit first:
                                      byte = a0 + 3 a1 + 9 a2 + 27 a3 + 81 a4  (the last byte is filled up with zeros)
  s:<matrix>     float16 [M, N/128]   scale of every group of 128 weights along the inputs
  shape:<matrix> int32 [2]            M (outputs), N (inputs)
  w:<matrix>     float16 [M, N]       only in the full-precision reference
matrices: b<i>.q, .k, .v, .o, .gate, .up, .down and head."""
import os, sys, json
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def pack_trits(t):
    a = (t.reshape(-1).astype(np.int16) + 1)
    a = np.concatenate((a, np.zeros((-len(a)) % 5, dtype=np.int16))).reshape(-1, 5)
    return (a * np.array([1, 3, 9, 27, 81])).sum(1).astype(np.uint8)


def unpack_trits(b, shape):
    b = b.astype(np.int16)
    a = np.stack([(b // 3 ** k) % 3 for k in range(5)], 1).reshape(-1)
    return (a[:shape[0] * shape[1]] - 1).reshape(shape).astype(np.int8)


def unpack(path):
    z = np.load(path)
    out = dict(cfg=json.loads(str(z["cfg"])), emb=z["emb"].astype(np.float32), g={}, t={}, s={}, w={})
    for k in z.files:
        if k.startswith("g:"):
            out["g"][k[2:]] = z[k].astype(np.float32)
        elif k.startswith("t:"):
            out["t"][k[2:]] = unpack_trits(z[k], tuple(z["shape:" + k[2:]]))
        elif k.startswith("s:"):
            out["s"][k[2:]] = z[k].astype(np.float32)
        elif k.startswith("w:"):
            out["w"][k[2:]] = z[k].astype(np.float32)
    return out


def main():
    import torch, net8
    tag = sys.argv[1]; name = sys.argv[2] if len(sys.argv) > 2 else tag
    ck = torch.load(os.path.join(HERE, "ck", tag + ".pt"), weights_only=False)
    c = ck["cfg"]
    net = net8.Net(c["D"], c["L"], c["H"], c["FF"], c["ctx"], bool(c["ternary"]))
    net.load_state_dict(ck["net"])
    d = dict(cfg=np.array(json.dumps(dict(c, tag=tag, steps_done=ck["step"], minutes=ck["spent"] / 60, done=ck["done"]))), emb=net.emb.detach().numpy().astype(np.float16))
    for i, b in enumerate(net.blocks):
        d["g:b%d.n1" % i], d["g:b%d.n2" % i] = b.n1.g.detach().numpy(), b.n2.g.detach().numpy()
    d["g:nf"] = net.nf.g.detach().numpy()
    zero, tot = 0, 0
    for n, l in net.lins():
        w = l.w.detach()
        if c["ternary"]:
            t, s = net8.ternarise(w)
            t = t.view_as(w).numpy().astype(np.int8)
            d["t:" + n], d["s:" + n] = pack_trits(t), s.squeeze(-1).numpy().astype(np.float16)
            d["shape:" + n] = np.array(w.shape, dtype=np.int32)
            assert (unpack_trits(d["t:" + n], tuple(w.shape)) == t).all()
            zero += int((t == 0).sum()); tot += t.size
        else:
            d["w:" + n] = w.numpy().astype(np.float16)
    os.makedirs(os.path.join(HERE, "net"), exist_ok=True)
    p = os.path.join(HERE, "net", name + ".npz")
    np.savez_compressed(p, **d)
    print(p, os.path.getsize(p), "bytes", ("share of zero weights %.4f of %d" % (zero / tot, tot)) if tot else "")


if __name__ == "__main__":
    main()
