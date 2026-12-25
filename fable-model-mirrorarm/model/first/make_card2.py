# -*- coding: utf-8 -*-
"""Makes card2.py from card.py (first sitting) by named replacements, so that every change is visible here.  Each old text must stand in card.py exactly once."""
import os
H = os.path.dirname(os.path.abspath(__file__))
s = open(os.path.join(H, "card.py"), encoding="utf-8").read()
CH = [
 # header
 ('''"""The step of msim.py (the first code: MacCormack, quarter cell or mirrored arm, forms P and V, side contact, thermal noise) as one program for the graphics processor.''',
  '''"""Second sitting: card.py with the read of the plan's added part A (cell2.py), with random numbers that may belong to the nodes of a coarser grid (NINT), and with five records per time.
Made from card.py by make_card2.py, which lists every change.  The step itself is unchanged.

The step of msim.py (the first code: MacCormack, quarter cell or mirrored arm, forms P and V, side contact, thermal noise) as one program for the graphics processor.'''),
 ("import cellmodel as M_\nfrom cellmodel import NU0, TAU, TEE, ZU\n", "import cell2 as M2\nimport cellmodel as M_\nfrom cellmodel import NU0, TAU, TEE, ZU\n"),
 # noise strengths per owner node
 ("aF = rx[3 * NN], aP = rx[4 * NN], aI = rx[5 * NN];", "* rb = rx - j;\n  const int i0 = j / NINT, i1 = (i0 + 1) * NINT <= NN - 1 ? i0 + 1 : i0, fr = j % NINT; const double w1 = (double)fr / NINT, w0 = 1.0 - w1;\n"
  "  const double aF = rb[3 * NN + i0 * NINT], aP = rb[4 * NN + i0 * NINT], aI = rb[5 * NN + i0 * NINT], bF = rb[3 * NN + i1 * NINT], bP = rb[4 * NN + i1 * NINT], bI = rb[5 * NN + i1 * NINT];"),
 ("u32 r[4]; philox(n / HOLD, (u32)j, k0, k1, r);", "u32 r[4]; philox(n / HOLD, (u32)i0, k0, k1, r);"),
 ("Fq = aF * a * normal(r[0], ZT); FP = aP * a * normal(r[1], ZT); if (aI > 0) FI = aI * normal(r[2], ZT); if (src) vn = aV * normal(r[3], ZT);",
  "Fq = aF * a * normal(r[0], ZT); FP = aP * a * normal(r[1], ZT); if (aI > 0) FI = aI * normal(r[2], ZT); if (src) vn = aV * normal(r[3], ZT);\n"
  "      if (fr) { philox(n / HOLD, (u32)i1, k0, k1, r); Fq = w0 * Fq + w1 * bF * a * normal(r[0], ZT); FP = w0 * FP + w1 * bP * a * normal(r[1], ZT); FI = w0 * FI + w1 * (bI > 0 ? bI * normal(r[2], ZT) : 0.0); }"),
 # records
 ("double* y = Y + 3 * ((size_t)b * NREC + i / DEC); if (j == NN - 1) y[0] = h - href; if (j == 0) y[1] = h - href; if (j == JC) y[2] = h; }",
  "double* y = Y + 5 * ((size_t)b * NREC + i / DEC); const double v = phi - im * P; if (j == NN - 1) { y[0] = v; y[2] = h - href; } if (j == 0) { y[1] = v; y[3] = h - href; } if (j == JC) y[4] = h; }"),
 # python side
 ("DEC=job.dec, NREC=nrec,", "DEC=job.dec, NREC=nrec, NINT=job.nint,"),
 ("Y = torch.zeros((B, nr, 3)", "Y = torch.zeros((B, nr, 5)"),
 ("R = M_.Reader(M_.slot_reads(job.nslots, job.Tset), shape=(B, 3))", "R = M_.Reader(M_.slot_reads(job.nslots, job.Tset), shape=(B, 5))"),
 ('''    with np.errstate(all="ignore"):
        Z = np.moveaxis(R.Z().reshape(len(M_.TR5), job.nslots, B, 3), 2, 0)
''', '''    Z = M2.finish(job, R)
'''),
 ('''    from msim import output
    return dict(Zr=Z[..., 0], Zl=Z[..., 1], Zc=Z[..., 2], Z=output(g, Z[..., 0], Z[..., 1]), umax=''', '''    return dict(Z, umax='''),
 ('''        g = M_.Geo(kind); job = M_.Job(g, [dict(tag="x", noise=1.0, seed=1, gc=0.1 if kind == "mirror" else 0.0, lc=50.0)])
''', '''        g = M_.Geo(kind); job = M2.Job(g, [dict(tag="x", noise=1.0, seed=1, gc=0.1 if kind == "mirror" else 0.0, lc=50.0)])
'''),
]
for old, new in CH:
    assert s.count(old) == 1, (s.count(old), old[:80])
    s = s.replace(old, new)
s = s.replace("const double R1 = rx[0], R2 = rx[NN], Gc = rx[2 * NN], * rb", "const double R1 = rx[0], R2 = rx[NN], Gc = rx[2 * NN]; const double* rb")
f = os.path.join(H, "card2.py"); assert not os.path.exists(f); open(f, "w", encoding="utf-8", newline="\n").write(s); print("card2.py written,", len(s), "characters,", len(CH), "changes")
