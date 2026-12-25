import io, os
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..") + "\\"
f = "report_texts.py"; s = io.open(d + f, encoding="utf-8-sig").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a); s = s.replace(a, b)
r("That part does not depend on the clock: the two laws are discretised differently where the rest density has a step. It is a grid effect.", "That part does not depend on the clock: the two laws are discretised differently where the rest density has a step. On 480 cells the quarter cell at +0.40 has 0.031 % (0.040 % with the late read ends) in place of 0.056 % (0.130 %), so it is an effect of the grid (rows of `tests3b.py`, read by `scratch\\\\fin1.py`).")
r("one of them (CARRY and OR at 38.864, +8.8 %) 2.8 times the chance of a ratio.", "the largest (CARRY and OR at 38.864, +8.8 %) is 2.8 times the chance of a ratio. They lie on both sides of 1.")
io.open(d + f, "w", encoding="utf-8", newline="\n").write(s)
f = "mk_rows.py"; s = io.open(d + f, encoding="utf-8-sig").read(); print(s.count("all different: "), s[s.index("rows in all") - 200: s.index("rows in all") + 300])
bad = 0
for p in ["result_second.json", "held_second.json", "rate3.json", "t9_A85-G-85.json"] + ["rows\\" + x for x in os.listdir(d + "rows")]:
    t = io.open(d + p, encoding="utf-8").read(); n = t.count("NaN") + t.count("Infinity"); bad += n
    if n: print(p, n)
print("NaN or Infinity in the result and row files:", bad)
