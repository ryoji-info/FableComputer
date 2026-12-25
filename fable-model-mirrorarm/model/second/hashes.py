# -*- coding: utf-8 -*-
"""SHA-256, size and time of the data files; a file that is listed already keeps its first line, a changed one gets a new line with the word "again".  Writes logs\\hashes.md and hashes.json"""
import glob, hashlib, json, os, time
HERE = os.path.dirname(os.path.abspath(__file__)); J = os.path.join(HERE, "hashes.json"); old = json.load(open(J)) if os.path.exists(J) else []
L = ["held_second.json", "result_second.json", "stage1b.json", "t3_detail.json", "t6b.json", "lin2_mirror_960.json", "t5_mirror960.json", "restC.json", "restC_lin.json", "failed_rows.json", "gridcheck_read.json", "designs_C.json", "t6c.json", "kwide.json", "memory.json", "lin_passive.json", "lin_passive2.json"] + sorted(os.path.relpath(f, HERE) for f in glob.glob(os.path.join(HERE, "rows", "*.json")) if not f.endswith(".job.json")) + [r"raw2\gridcheck.json"] + sorted(os.path.relpath(f, HERE) for f in glob.glob(os.path.join(HERE, "raw2", "held_more_*.json")))
for f in L:
    p = os.path.join(HERE, f)
    if os.path.exists(p):
        h = hashlib.sha256(open(p, "rb").read()).hexdigest(); same = [x for x in old if x["file"] == f]
        if not any(x["sha256"] == h for x in same):
            old.append(dict(file=f, sha256=h, size=os.path.getsize(p), time=time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(p))), again=bool(same)))
json.dump(old, open(J, "w"), indent=1); last = {x["file"]: x for x in old}
t = "| file | time | size | SHA-256 |\n|---|---|---|---|\n" + "\n".join("| `%s`%s | %s | %d | %s |" % (x["file"], " (written again)" if x["again"] else "", x["time"], x["size"], x["sha256"]) for x in last.values())
open(os.path.join(HERE, "logs", "hashes.md"), "w", encoding="utf-8").write(t + "\n"); print(t)
