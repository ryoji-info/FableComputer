# -*- coding: utf-8 -*-
"""make_copies.py (lane physics, 27 December 2026): copies the cloud task's kinetic programs into this folder under new names (cl_*.py) with a first line that says where they come from and what was changed.
The only change: the cloud task had no SciPy and used its own stand-ins for quad and brentq (quad_standin.py); here SciPy's own routines are used, so the stand-in is taken out."""
import hashlib
import os

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "cloud", "part8-cloud-model", "model")
HERE = os.path.dirname(os.path.abspath(__file__))
SCI = '''    """the package's kinetic program, with SciPy's own quad and brentq (the cloud task's stand-ins are taken out)"""
    import scipy.integrate, scipy.optimize  # noqa  (must be there)
    global STANDIN
    STANDIN = False
'''


def sha(b):
    return hashlib.sha256(b).hexdigest()


def put(src, dst, reps, what):
    raw = open(os.path.join(SRC, src), "rb").read()
    s = raw.decode("utf-8").replace("\r\n", "\n")
    for a, b in reps:
        assert s.count(a) == 1, (src, s.count(a), a[:60])
        s = s.replace(a, b)
    head = "# COPY of part8/cloud/part8-cloud-model/model/%s (the author's cloud task of 26 December 2026; SHA-256 of the original %s). Changed: %s\n" % (src, sha(raw)[:16], what)
    open(os.path.join(HERE, dst), "w", encoding="utf-8", newline="\n").write(head + s)
    print("%-14s -> %-18s original %s" % (src, dst, sha(raw)))


a = s0 = open(os.path.join(SRC, "kin_gate.py"), encoding="utf-8").read().replace("\r\n", "\n")
i, j = a.index('    """the package\'s kinetic program; when SciPy'), a.index("    sys.path.insert(0, phys)")
put("kin_gate.py", "cl_kin_gate.py", [(a[i:j], SCI)], "the stand-ins for SciPy taken out, SciPy's own routines used; nothing else")
put("k0_check.py", "cl_k0_check.py", [("import kin_gate as kg", "import cl_kin_gate as kg"), ("torch.set_num_threads(4)", "torch.set_num_threads(3)")], "module name; 3 threads in place of 4")
put("k1_read.py", "cl_k1_read.py", [], "nothing")
put("k2_row.py", "cl_k2_row.py", [("import kin_gate as kg", "import cl_kin_gate as kg")], "module name")
