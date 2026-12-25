# -*- coding: utf-8 -*-
"""End checks: both packages against the lists of hashes made before the model work; no __pycache__; the row files, the driver's result file and my own first result file unchanged since I read them.  Writes check_end.log / check_end.json"""
import hashlib, json, os, time
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.environ.get("WORK_FOLDER", "."); T, OUT = [], {}
sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()


def test(name, ok, detail):
    T.append(dict(name=name, passed=bool(ok), detail=detail)); print(("ok      " if ok else "FAILED  ") + name + ": " + detail)


for part, folder in (("Part VI", r"part6\package\fable-model-driftgate"), ("Part V", r"part5\package\fable-model-dualgate")):
    lst = os.path.join(ROOT, "part7", "model", "common", "part%d_package_before.sha256" % (6 if part == "Part VI" else 5)); want = {}
    for line in open(lst, encoding="utf-8-sig"):
        if line.strip():
            h, s, p = line.rstrip("\r\n").split(None, 2); want[p.replace("/", "\\").lstrip("*")] = (h.lower(), int(s))
    base = os.path.join(ROOT, folder); have = {os.path.relpath(os.path.join(d, f), base) for d, _, fs in os.walk(base) for f in fs}
    miss = [p for p in want if p not in have]; new = sorted(have - set(want)); ch = [p for p in want if p in have and (os.path.getsize(os.path.join(base, p)), sha(os.path.join(base, p))) != (want[p][1], want[p][0])]
    test(part + "'s package is unchanged", not (miss or new or ch), "%d files in the list, %d changed, %d missing, %d new" % (len(want), len(ch), len(miss), len(new)) + ("" if not (miss or new or ch) else ": " + "; ".join((ch + miss + new)[:5])))
pc = [d for base in (os.path.join(ROOT, r"part6\package"), os.path.join(ROOT, r"part5\package"), os.path.join(ROOT, r"part7\contact"), os.path.join(ROOT, r"part7\model\second"), os.path.join(ROOT, r"part7\model\common"), H) for d, ds, _ in os.walk(base) if os.path.basename(d) == "__pycache__"]
test("no folder __pycache__", not pc, "%d found in both packages, the contact test, the folders second and common and in mine%s" % (len(pc), "" if not pc else ": " + "; ".join(pc[:4])))
import rowsio as IO
IO.load_all(); old = json.load(open(os.path.join(H, "check_rows.json"), encoding="utf-8"))
def find(o, name):
    if isinstance(o, dict):
        if name in o and isinstance(o[name], dict) and "sha256" in o[name]:
            return o[name]["sha256"]
        for v in o.values():
            r = find(v, name)
            if r:
                return r
    if isinstance(o, list):
        for v in o:
            r = find(v, name)
            if r:
                return r
bad = [f for f in IO.FILES if find(old, f) != IO.FILES[f]["sha256"]]; test("the row files are unchanged since step 4", not bad, "%d files%s" % (len(IO.FILES), "" if not bad else "; differ or not in the list: %s" % bad))
r = sha(os.path.join(H, "..", "second", "result_second.json")); test("the driver's result file is the one that was compared", r == "05833ab714f6adc05c6fdfc34d9054ae9c78e642b7f0bacc902cb7c1bb34c4f1", r)
r = sha(os.path.join(H, "recount_second.json")); test("my result file is the one whose hash was written before the comparison", r == "5bf20d998af89904b50399c6c312e90d05054243d6a1bfb191677e241ee3b3e7", r)
OUT["row_files"] = {f: IO.FILES[f]["sha256"] for f in IO.FILES}; now = time.strftime("%H:%M:%S"); print("time of these checks: %s JST" % now); print("%d tests, %d failed" % (len(T), sum(not t["passed"] for t in T)))
json.dump(dict(tests=T, time=now, **OUT), open(os.path.join(H, "check_end.json"), "w"), indent=1)
