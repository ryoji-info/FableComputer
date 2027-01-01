# lane check, part (2a): clean passes of the rebuilt network against lane err's stored reference numbers. Own code only (c2_net.py).
import json, os, sys, time, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c2_net as C
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
E = json.load(open(os.path.join(HERE, "..", "err", "result_err.json"), encoding="utf-8"))
P = C.windows()
out = dict(made_by="lane check, c2_base.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), numpy=np.__version__, label="a small ternary network (a second program)")
raw = {}
for f in P["files"]:
    b = open(f["file"], "rb").read()
    raw[f["file"]] = b
    assert hashlib.sha256(b).hexdigest() == f["sha256"], f["file"]
print("8 source texts: SHA-256 equal to the list")
tok = np.array([[*raw[w["file"]][w["first_byte"]:w["first_byte"] + 257]] for w in P["windows"]], dtype=np.int64)
x, y = tok[:, :-1], tok[:, 1:]
S = slice(P["scored_from"], P["T"]); tgt = y[:, S]
np.savez_compressed(os.path.join(HERE, "out", "c2_tokens.npz"), x=x, y=y)
nets = {}
def run(name, dtype, form):
    t = time.time()
    if (name, dtype) not in nets:
        nets[(name, dtype)] = C.Net(name, dtype)
    z = nets[(name, dtype)].forward(x, form)[:, S]
    print(f"{name} {dtype.__name__} {form}: {time.time()-t:.2f} s")
    return z
R = E["network"]["reference_numbers"]
z32 = run("ternary", np.float32, "odd"); z64 = run("ternary", np.float64, "odd")
zq = run("ternary", np.float32, "q80"); zn = run("ternary", np.float32, None); zf = run("full", np.float32, None)
lp = {k: C.logp(v) for k, v in dict(odd32=z32, odd64=z64, q80=zq, none=zn, full=zf).items()}
def st(a, b):
    k = C.kl(lp[a], lp[b])
    return dict(kl=float(k.mean()), kl_other_way=float(C.kl(lp[b], lp[a]).mean()), same_top=float((lp[a].argmax(-1) == lp[b].argmax(-1)).mean()))
loss = lambda a: float(-np.take_along_axis(lp[a], tgt[..., None], -1).mean())
right = lambda a: float((lp[a].argmax(-1) == tgt).mean())
base = E["network"]["base"]
out["loss"] = {k: loss(k) for k in lp}; out["top_byte_right"] = {k: right(k) for k in lp}
print("loss", out["loss"], "| err: odd", R["loss_scored_positions_nats_per_byte"], base["8-bit blocks (odd form) against no 8-bit blocks"]["loss_a"], " full", E["network"]["temperature"]["results"]["full"]["loss_at_T_1"])
print("top byte right", out["top_byte_right"], "| err 0.5732 and 0.5776")
out["pairs"] = {"8-bit blocks (odd) against none": st("none", "odd32"), "8-bit blocks (Q8_0) against none": st("none", "q80"), "Q8_0 against odd": st("odd32", "q80"), "32 against 64 bits": st("odd64", "odd32")}
for k, v in out["pairs"].items():
    print(k, v)
print("err:", {k: (v["kl"], v["same_top"]) for k, v in base.items() if isinstance(v, dict) and "kl" in v})
# logits of window 0 against the stored ones
d = []
for pos, v in R["logits_window0"].items():
    mine = z32[0, int(pos) - 128, :8]
    d.append(np.abs(mine - np.array(v)).max()); print("position", pos, "largest difference of the 8 stored logits: 32 bits %.3f" % d[-1], " 64 bits %.3f" % np.abs(z64[0, int(pos) - 128, :8] - np.array(v)).max())
tb = np.array(R["top_bytes_window0"]); mine = z32[0].argmax(-1)
print("top bytes of window 0 equal:", int((mine == tb).sum()), "of", len(tb))
out["logits_window0_largest_difference"] = float(max(d)); out["top_bytes_window0_equal"] = [int((mine == tb).sum()), len(tb)]
# whole numbers of the first matrix: block sums of b0.q, window 0, position 128, outputs 0 to 3
n = nets[("ternary", np.float64)]
h = n.norm("b0.n1", n.emb[x[0]])
q, dd = n.blocks(h, "odd")
bs = (n.t["b0.q"][:4].reshape(4, 8, 32) * q[128].reshape(1, 8, 32)).sum(-1)
ok = np.array_equal(bs.astype(int), np.array(R["block_sums_b0q_window0_position128_outputs0to3"]))
rel = np.abs(dd[128] / np.array(R["block_scales_b0q_window0_position128"]) - 1).max()
print("block sums of the first matrix equal:", ok, "; block scales: largest relative difference %.1e" % rel)
out["first_matrix_block_sums_equal"] = bool(ok); out["first_matrix_scales_largest_relative_difference"] = float(rel)
# zeros, parameters
z = sum(int((t == 0).sum()) for t in n.t.values()); tot = sum(t.size for t in n.t.values())
extra = n.emb.size + sum(g.size for g in n.g.values()); scales = sum(s.size for s in n.s.values())
out["ternary_weights"] = tot; out["zeros_share"] = z / tot; out["parameters_without_scales"] = tot + extra
print("ternary weights", tot, "zeros %.4f" % (z / tot), "embedding and norms", extra, "sum", tot + extra, "scales", scales, "(err: 2,686,976; 32.6 %; 2,754,816)")
# error-to-signal of the 8-bit blocks in the sums (dB), of every matrix, with the inputs of the 8-bit pass
rec = {}
class Rec:
    def __call__(self, net, name, q, d): return 0 * d[:, :1]
def ratio(net):
    r = {}
    orig = net.mat
    def mat(nm, xx, form, err):
        q, d = net.blocks(xx, "odd"); yq = (q * d[..., None]).reshape(xx.shape) @ net.W[nm].T; y0 = xx @ net.W[nm].T
        r[nm] = (float((y0.astype(float) ** 2).mean()), float(((yq - y0).astype(float) ** 2).mean()))
        return yq
    net.mat = mat; net.forward(x, "odd"); net.mat = orig
    return r
r = ratio(nets[("ternary", np.float64)])
db = {k: 10 * np.log10(a / b) for k, (a, b) in r.items()}
theirs = base["signal to error of the 8-bit blocks, dB, odd form"]
print("signal to error of the 8-bit blocks: largest difference to err's 29 values %.2f dB" % max(abs(db[k] - theirs[k]) for k in db))
pm = -10 * np.log10(np.mean([10 ** (-v / 10) for v in db.values()]))
print("power mean over the matrices %.2f dB (err %.2f)" % (pm, base["signal to error of the 8-bit blocks, dB, odd form, all matrices (power mean)"]))
out["signal_to_error_8bit_blocks_dB"] = db; out["signal_to_error_power_mean_dB"] = float(pm)
json.dump(out, open(os.path.join(HERE, "out", "c2_base.json"), "w", encoding="utf-8"), indent=1)
