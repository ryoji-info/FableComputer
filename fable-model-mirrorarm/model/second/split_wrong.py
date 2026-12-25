# -*- coding: utf-8 -*-
"""19:55 JST: rows\\tune_02.json and rows\\test_04.json hold rows of MC1 with a wrong K (not valid) and rows of MC2 (valid).  The two files go unchanged into rows_wrong_K\\ (same SHA-256), with their job
files, logs and the choice that was frozen from the wrong rows; the rows of MC2 are written, unchanged, into rows\\tune_02_MC2.json and rows\\test_04_MC2.json."""
import hashlib, json, os, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); A, B = os.path.join(HERE, "rows"), os.path.join(HERE, "rows_wrong_K"); os.makedirs(B, exist_ok=True); sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest(); moved = {}
for n in ("tune_02", "test_04"):
    src = os.path.join(A, n + ".json"); h = sha(src); d = json.load(open(src)); keep = [r for r in d["rows"] if r["set"] == "MC2"]; assert {r["set"] for r in d["rows"]} == {"MC1", "MC2"} and len(keep) * 2 == len(d["rows"])
    new = dict(d, rows=keep, note="the rows of MC2 of rows_wrong_K\\%s.json (SHA-256 %s), unchanged; the rows of MC1 in that file ran with a wrong stiffness K and are not valid" % (n, h)); f = os.path.join(A, n + "_MC2.json"); json.dump(new, open(f + ".tmp", "w")); os.replace(f + ".tmp", f)
    back = json.load(open(f))["rows"]; assert back == keep
    for x in (".json", ".job.json", ".log"):
        shutil.move(os.path.join(A, n + x), os.path.join(B, n + x))
    assert sha(os.path.join(B, n + ".json")) == h; moved["rows\\%s.json" % n] = "rows_wrong_K\\%s.json" % n; print("%s.json: %d rows of MC2 kept in rows\\%s_MC2.json (SHA-256 %s), original moved, SHA-256 %s" % (n, len(keep), n, sha(f), h))
shutil.move(os.path.join(A, "choice_MC1_oldK.json"), os.path.join(B, "choice_MC1.json")); moved["rows\\choice_MC1_oldK.json"] = "rows_wrong_K\\choice_MC1.json"
j = os.path.join(HERE, "hashes.json"); L = json.load(open(j))
for x in L:
    x["file"] = moved.get(x["file"], x["file"])
json.dump(L, open(j, "w"), indent=1); print("left in rows\\:", sorted(x for x in os.listdir(A) if x.endswith(".json") and not x.endswith(".job.json")))
