# -*- coding: utf-8 -*-
"""build_result.py (lane design): result_design.json, every number of the lane's tables under a clear key, with unit and label.  Made from the lane's own result files; no number is typed here except where "assumed" says so."""
import hashlib
import json
import os
import platform
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ld = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8")) if os.path.exists(os.path.join(HERE, f)) else None
sha = lambda f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest()
ONE = "in-model, one program (the design program: leap8.py without noise and with random rows, adj8.py for the noise to first order)"
P = ld("predictions8.json")
pred = {}
for s in P["sets"]:
    pred[s["name"]] = {k: dict(step=o["step"], theta_deg=o["theta_deg"], per_K=[{x: r[x] for x in ("K", "F_plain", "F_parity", "rms_v_minus_c_noise_free", "ratio_dB_with_noise") if x in r} for r in o["per_K"]]) for k, o in s["programs"].items()}
out = dict(lane="design", made_by="Claude Opus 5.6 (subagent)", time=time.strftime("%Y-%m-%d %H:%M:%S JST"), python="PY_SYS " + platform.python_version(), libraries=dict(numpy=__import__("numpy").__version__, scipy=__import__("scipy").__version__, torch=__import__("torch").__version__), device="processor",
           label_default=ONE, units="steps = the read of one cell with weight +1 and the full clock; F_plain = 0.5 / spread, F_parity = 1 / spread (thirds of a step for the sets B2)",
           predictions=dict(file="predictions8.json", sha256=sha("predictions8.json"), stored="2026-12-27 04:16:46 JST", summary=pred, expected_in_the_codes=P["expected_in_the_codes"]),
           cloud_check=dict(label=ONE, **(ld("cloud_check.json") or {})),
           question_a=dict(label=ONE, what="F against K from the lane's own rows with independent noise", data=ld("q_a.json")),
           question_b=dict(label=ONE, what="slot, clock that stays on, longer reads", data=ld("q_b.json")),
           question_c=dict(label=ONE, what="weight on the inner S gate alone", data={"0.85": ld("q_c_85.json"), "0.40": ld("q_c_40.json")}),
           question_d=dict(label=ONE + "; mV: arithmetic on the gate voltages of Part VII's Table 4", what="how exact things must be", data=ld("q_d_exact.json"), budget=ld("q_d_budget.json"), budget_label="arithmetic; the errors are assumed examples"),
           question_e=dict(label=ONE + "; largest rows: arithmetic with a normal distribution", what="input codes side by side", data=ld("q_efg.json")["e"], for_a_reader_with_few_levels=ld("q_levels.json")),
           question_f=dict(label="arithmetic on the noise of the design program", what="two thresholds and three symbols on a row of K cells", data=ld("q_efg.json")["f"]),
           question_g=dict(label="arithmetic on the noise of the design program", what="a row of 128 cells against eight rows of 16", data=ld("q_efg.json")["g"]),
           design_choice="design_choice8.json")
txt = json.dumps(out, indent=1, allow_nan=False)
open(os.path.join(HERE, "result_design.json"), "w", encoding="utf-8").write(txt)
print("result_design.json", len(txt), "bytes", sha("result_design.json"), time.strftime("%H:%M:%S"))
