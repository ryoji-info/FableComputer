# -*- coding: utf-8 -*-
"""Writes down the SHA-256 and the time of a data file when it is complete for the first time (hashes.json); never changes an entry that is there.
usage: hashes.py            all row files and data files that exist and are not in the list yet"""
import glob, hashlib, json, os, time
HERE = os.path.dirname(os.path.abspath(__file__)); HF = os.path.join(HERE, "hashes.json"); H = json.load(open(HF, encoding="utf-8")) if os.path.exists(HF) else {}
known = {"held2_first.json": "b8a4a1d19cb922413448b6a5995f24192616f0380a204267142444bd294e6b05", "small2_first.json": "c2e113d25447f822dbfe1044d2b9c035792502a7a3d115550eb67aefac287ec4", "choice.json": "e697a4c183065079dc16aa90f5758916d61a5e80af93f65c128967508a07e2a9",
         "rows/tune_0.json": "f991b657d581331b314dd41f0f1148e6d43100c36733262c9a5de87b089b2d84", "rows/tune_1.json": "3c69f43fe8fd4aff951b1ef6fb1811355749ed146d6d7d5895659408e0f9c7ae"}      # written down by hand in notes.md when they were complete
order = lambda p: (["held2_first.json", "small2_first.json", "small2_199.json", "b_grid_199.json"] + ["rows/%s_%d.json" % (k, i) for k in ("tune", "test", "quarter") for i in range(20)] + ["choice.json", "result_first.json"]).index(p)
new = []
for f in ["held2_first.json", "small2_first.json", "small2_199.json", "b_grid_199.json", "choice.json", "result_first.json"] + ["rows/" + os.path.basename(x) for x in glob.glob(os.path.join(HERE, "rows", "*.json")) if not x.endswith(".job.json")]:
    p = os.path.join(HERE, f)
    if os.path.exists(p) and f not in H:
        h = hashlib.sha256(open(p, "rb").read()).hexdigest(); assert f not in known or known[f] == h, f; H[f] = [time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(p))), h]; new.append(f)
H = {k: H[k] for k in sorted(H, key=order)}; json.dump(H, open(HF, "w", encoding="utf-8"), indent=1)
for f in new:
    print("%s  %s  %s" % (H[f][0], H[f][1], f))
