# Blind recount of the second code, Part VIII round 1. Loader of the stored arm rows.
# Written from PLAN8.md, result_schema8.md and second\ROWS8.md alone, before any reader, result file or report of the
# driver was opened. Reads second\rows\<set>_<part>_gNN.json and second\raw\*.json; writes nothing.
import json, os, re, glob, hashlib
import numpy as np

SEC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "second")
ROWS = os.path.join(SEC, "rows")
RAW = os.path.join(SEC, "raw")
ENDS = [38.864, 42.864, 46.864]
KIND = {"P": 0, "N": 1}
NAME = re.compile(r"^(?P<set>[A-Z0-9]+(?:-[A-Z]+)?-(?:85|40))_(?P<part>tune0|tune1|test1|test2|twin1)_g(?P<g>\d\d)\.json$")


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest().upper()


def files():
    out = {}
    for p in sorted(glob.glob(os.path.join(ROWS, "*.json"))):
        b = os.path.basename(p)
        if b.startswith("choice8_"):
            continue                      # results of the driver: not opened before step (4)
        m = NAME.match(b)
        if not m:
            raise SystemExit("unexpected file name " + b)
        out.setdefault((m["set"], m["part"]), {})[int(m["g"])] = p
    return out


def engine_label(head, run):
    e = head["engine"]
    return e["device"] + " " + run["precision"]


class Part:
    """All groups of one part of one set, as arrays with the axes (group, cell, kind, slot[, read end])."""

    def __init__(self, st, part, paths):
        G = sorted(paths)
        if G != list(range(1, len(G) + 1)):
            raise SystemExit("groups of %s %s are not 1..n: %s" % (st, part, G))
        n = len(G)
        self.set, self.part, self.n = st, part, n
        self.y = np.full((n, 16, 2, 17, 3), np.nan + 1j * np.nan, complex)
        self.g = np.full((n, 16, 2, 17), np.nan)
        self.q = np.full((n, 16, 2, 17), np.nan)
        self.trit = np.full((n, 16, 2, 17), 99, int)
        self.state = np.full((n, 16, 2, 17), "?", dtype="U1")
        self.zero = np.full((n, 16, 2, 17), "?", dtype="U9")
        self.drawn = np.full((n, 16, 2, 17), np.nan)
        self.eps = np.full((n, 16, 2), np.nan)
        self.seed = np.full((n, 16, 2), -1, dtype=np.int64)
        self.scale = np.full((n, 16, 2), np.nan)
        self.umax = np.full((n, 16, 2), np.nan)
        self.dmin = np.full((n, 16, 2), np.nan)
        self.lost = np.zeros((n, 16, 2), bool)
        self.friction = np.full((n, 16, 2), np.nan)
        self.clock = np.full((n, 16, 2), np.nan)
        self.draw_seed = np.full((n, 2), -1, dtype=np.int64)
        self.engine, self.head, self.path, self.row_engine = [], [], [], []
        self.problems = []
        seen = set()
        for gi, g in enumerate(G):
            with open(paths[g], encoding="utf8") as f:
                d = json.load(f)
            if d.get("read_ends") != ENDS:
                self.problems.append((g, "read ends", d.get("read_ends")))
            if (d.get("set"), d.get("part"), d.get("group")) != (st, part, g):
                self.problems.append((g, "head name", d.get("set"), d.get("part"), d.get("group")))
            if len(d["rows"]) != 32:
                self.problems.append((g, "rows in file", len(d["rows"])))
            self.path.append(paths[g])
            self.head.append({k: v for k, v in d.items() if k != "rows"})
            labels = sorted({engine_label(d, r) for r in d["runs"]})
            self.engine.append("+".join(labels))
            rowlab = set()
            for r in d["rows"]:
                c, k = r["cell"] - 1, KIND[r["kind"]]
                key = (r["set"], r["part"], r["group"], r["cell"], r["kind"])
                if key[:3] != (st, part, g) or key in seen:
                    self.problems.append((g, "row name", key))
                seen.add(key)
                if len(r["y"]) != 17 or len(r["g"]) != 17 or len(r["states"]) != 17 or len(r["trit"]) != 17 or len(r["q"]) != 17:
                    self.problems.append((g, "slots", key))
                for s in range(17):
                    for e in range(3):
                        a, b = r["y"][s][e]
                        self.y[gi, c, k, s, e] = complex(np.nan if a is None else a, np.nan if b is None else b)
                self.g[gi, c, k] = r["g"]
                self.q[gi, c, k] = r["q"]
                self.trit[gi, c, k] = r["trit"]
                self.state[gi, c, k] = list(r["states"])
                self.zero[gi, c, k] = r["zero"] if isinstance(r["zero"], list) else [r["zero"]] * 17
                self.drawn[gi, c, k] = r["drawn"] if "drawn" in r else r["input_bit"]
                self.eps[gi, c, k] = r["eps"]
                self.seed[gi, c, k] = -1 if r["seed"] is None else r["seed"]
                self.scale[gi, c, k] = r["noise_scale"]
                self.umax[gi, c, k] = r["umax"]
                self.dmin[gi, c, k] = r["density_min"]
                self.lost[gi, c, k] = r["lost"] or (r["lost_at"] is not None)
                self.friction[gi, c, k] = r["friction_ps"]
                self.clock[gi, c, k] = r["clock"]
                self.draw_seed[gi] = r["draw_seed"]
                if "inner" in r or "outer" in r:
                    self.problems.append((g, "other levels in a counted row", key))
                if "engine" in r:
                    rowlab.add((r.get("device"), r["engine"], r.get("generator")))
            self.row_engine.append(sorted(rowlab, key=str))
        self.engine = np.array(self.engine)


def load_all(cache=None):
    F = files()
    return {k: Part(k[0], k[1], v) for k, v in F.items()}


def raw(name):
    with open(os.path.join(RAW, name), encoding="utf8") as f:
        return json.load(f)


def raw_many(pattern):
    out = []
    for p in sorted(glob.glob(os.path.join(RAW, pattern))):
        with open(p, encoding="utf8") as f:
            d = json.load(f)
        for r in d["rows"]:
            r["_file"] = os.path.basename(p)
            r["_engine"] = d["engine"]["device"] + " " + d["runs"][0]["precision"]
            out.append(r)
    return out


if __name__ == "__main__":
    import time
    t = time.time()
    D = load_all()
    nrows = 0
    for k in sorted(D):
        p = D[k]
        nrows += p.n * 32
        lab = {e: int((p.engine == e).sum()) for e in sorted(set(p.engine))}
        print("%-9s %-6s groups %3d  lost %d  nan %d  problems %d  engines %s" %
              (k[0], k[1], p.n, int(p.lost.sum()), int(np.isnan(p.y).sum()), len(p.problems), lab))
        for q in p.problems[:5]:
            print("      ", q)
    print("arm rows", nrows, "files", sum(D[k].n for k in D), "seconds %.1f" % (time.time() - t))
