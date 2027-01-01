# lane check: how much of lane err's held-out text stands word for word in its training text (the Parts share references and phrases)?
# For every held-out byte: do the 32 (48, 64) bytes that end with it occur anywhere in the training nine tenths?
import json, os, time
HERE = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(HERE, "..", "err", "net", "positions8.json"), encoding="utf-8"))
raw = [open(f["file"], "rb").read() for f in P["files"]]; cut = [f["held_out_from"] for f in P["files"]]
out = dict(made_by="lane check, c9_overlap.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), rows=[])
for n in (32, 64):
    S = set()
    for r, c in zip(raw, cut):
        S.update(r[i:i + n] for i in range(c - n + 1))
    tot = hit = 0; per = {}
    for f, r, c in zip(P["files"], raw, cut):
        h = [r[i - n + 1:i + 1] in S for i in range(c + n - 1, len(r))]
        per[f["part"]] = round(sum(h) / len(h), 3); tot += len(h); hit += sum(h)
    w = [r for r in P["windows"]]; ws = []
    idx = {f["part"]: k for k, f in enumerate(P["files"])}
    for x in w:
        r = raw[idx[x["part"]]]; a = x["first_byte"]; h = [r[i - n + 1:i + 1] in S for i in range(a + 129, a + 257)]; ws.append(round(sum(h) / len(h), 2))
    out["rows"].append(dict(bytes_in_a_row=n, share_of_held_out_bytes=hit / tot, per_part=per, scored_windows=ws)); print(n, "bytes in a row also in the training text: share of all held-out bytes %.3f" % (hit / tot), per, "scored windows", ws)
json.dump(out, open(os.path.join(HERE, "out", "c9_overlap.json"), "w", encoding="utf-8"), indent=1)
