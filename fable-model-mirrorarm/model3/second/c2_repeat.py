# -*- coding: utf-8 -*-
"""Rows that the earlier subagent stored before the PC was started again (12:33 to 12:51, 24 December 2026) run once more on the card and compared digit by digit: the same program, the same seeds.
    through with_gpu.py:   c2_repeat.py run       68 rows of 17 slots without the loop (v0 rows, Q3-85, tuning rows of the sets of 2.3), 24 held rows of the tables, and 8 loop rows of ACC-85 (4 groups, scale 1, s_stage 1; the loop closed again)
    -> logs\\c2_repeat.txt.  Nothing is stored in rows\\; no count uses these rows.
Subagent of part 2 that took the folder over at 17:46 (Claude Opus 5.6)."""
import glob
import os
import sys
import time

import numpy as np

import arms4 as A
import c2_state as S

HERE = os.path.dirname(os.path.abspath(__file__)); LOG = []
OUT = ("y", "y_right", "y_left", "y_wall", "umax", "density_min", "umax_slots", "density_min_slots", "lost", "lost_at", "umax_at", "density_min_at", "file")


def say(t):
    LOG.append(time.strftime("[%H:%M:%S] ") + t); print(LOG[-1], flush=True)


def got(pattern):
    return [r for f in sorted(glob.glob(os.path.join(HERE, "rows", pattern))) for r in A.load(f)["rows"]]


def compare(old, new, what):
    d = max(float(np.abs(a[k] - np.array(A.unpack(A.pack(b[k])))).max()) for a, b in zip(old, new) for k in ("y", "y_right", "y_left")); e = max(abs(a[k] - b[k]) for a, b in zip(old, new) for k in ("umax", "density_min"))
    say("%s: %d rows again; largest difference of an output y %.1e, of the largest speed or the lowest density %.1e: %s" % (what, len(old), d, e, "PASSED (the same to the last stored digit)" if d == 0 and e == 0 else "DIFFERENT")); return d == 0 and e == 0


def main():
    strip = lambda r: {k: v for k, v in r.items() if k not in OUT}; good = True
    Q = got("c2_Q3-85_*.json"); Z = [r for r in got("c2_zero_*.json") if r["arm_type"] == "A85"]; T = got("c2_tune_ACC-40_*.json") + got("c2_tune_SER-85_*.json")
    X = Z[:8] + Q[::14][:44] + T[::5][:16]; new, _ = A.run_rows([strip(r) for r in X]); good &= compare(X, new, "v0 rows (8), Q3-85 (%d, noise scales 0, 1, 2), tuning rows of ACC-40 and SER-85 (%d)" % (len(Q[::14][:44]), len(T[::5][:16])))
    H = got("c2_table_A85_*.json")[::21][:12] + got("c2_table_A85S_*.json")[::14][:12]; new, _ = A.run_rows([strip(r) for r in H], nslot=3); good &= compare(H, new, "held rows of the tables (12 of A85, 12 of A85S)")
    D = S.stored(); G = [S.group("ACC-85", k, 1, 1, g) for k in ("toggle", "hold") for g in (0, 1)]; new, _ = S.run_loop(G); old = [D["ACC-85", q["kind"], 1, 1, q["group"], a] for q in G for a in ("a", "b")]; good &= compare(old, new, "loop rows of ACC-85, noise scale 1, s_stage 1, with the loop closed again (4 groups)")
    same = all(a["stage_level"] == b["stage_level"] and a["stage_written"] == b["stage_written"] and max(abs(x - y) for x, y in zip(a["stage_v"] + a["stage_random"], b["stage_v"] + b["stage_random"])) < 1e-12 for a, b in zip(old, new)); say("the stage's reads, random numbers, decisions and written levels of these 4 groups are the same: %s" % same); good &= same
    open(os.path.join(HERE, "logs", "c2_repeat.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n"); return good


if __name__ == "__main__":
    sys.exit(0 if main() else 3)
