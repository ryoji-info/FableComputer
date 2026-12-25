# -*- coding: utf-8 -*-
"""Collects everything into gap.json: held states, shares, what is left of the gap, Table 2 and Table 5, Figure 4, small signal, Section 8, comparisons with stored rows, the list of places.
Run after analyse.py json, ranges.py, regress.py, method_checks.py and section8_read.py.  A value that does not exist or that failed is null.
Subagent "gap", 23 December 2026."""
import json, math, os, time
import places_table as PT
import gap_table2 as T2
import gap_fig4 as F4
HERE = os.path.dirname(os.path.abspath(__file__))


def clean(x):
    """not a number, or infinite: null"""
    if isinstance(x, dict):
        return {str(k): clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [clean(v) for v in x]
    return None if isinstance(x, float) and not math.isfinite(x) else x


def load(n):
    p = os.path.join(HERE, n)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def hashes():
    out = {}
    for l in open(os.path.join(HERE, "hashes.txt"), encoding="utf-8-sig"):
        p = l.split()
        if len(p) >= 5:
            out.setdefault(p[2], dict(sha256=p[0], bytes=int(p[1]), complete_at=p[4]))
    return out


J = dict(
    what="Part VI's two codes without a contact: how much each error at the ends of the cell and the number of conditions explain of the gap between the codes, and what that means for the published text",
    made_by="subagent gap (Claude Opus 5.6)", written=time.strftime("%Y-%m-%d %H:%M:%S"),
    definitions=dict(
        designs={"N 0.140": "no drift, clock 0.140", "N 0.120": "no drift, clock 0.120", "D 0.060": "final design, half of each code's own threshold, clock 0.060"},
        states="held bit states, level -0.20 (bit 0) and +0.40 (bit 1), three slots, third slot read, read end 38.864, no noise",
        gap="first code minus second code, per cent of the second code's value; angles in degrees",
        first_code_key="number|zero|mirror: number two (published), one (density kept while fluid flows out), pressure (pressure kept); zero True = stress at x = 0 set exactly to zero whenever it is set, False = published mirror; mirror even (published), mass (mass balance), wave (the form of this morning, contact_first.py)",
        second_code_key="place|number|drain|time: place outside (published, ghost cell), mirror (ghost cell at 2 H0 - h), x0 (at x = 0); number two, one, pressure as above, 2.0 = a test only; drain outside (published) or end (x = L); time start or mid of the step",
        causes=dict(P="place of the density, second code", N="number of conditions while fluid flows out, both codes", D="place of the drain condition, second code", T="state at x = 0 at the middle of the time step, second code (not in the published rows; came in with control/source_forms.py)", Z="stress at x = 0 exactly zero whenever it is set, first code", M="mirror of the current by the mass balance, first code"),
        share="part of the published gap that goes away when the cause is put right, averaged over all orders (24 in the second code, 6 in the first), with the smallest and largest value over the orders",
        every_end_right="first code: N, Z and M put right; second code: P, N, D and T put right; 'density' or 'pressure' names what the source end keeps while fluid flows out"),
    held=load("analysis.json"), ranges=load("ranges.json"),
    table2=dict(what="held states of the ten grid points of Part VI's Table 2 and of the control at three weaker clocks; every list: published, every end right with the density kept, with the pressure kept", points=T2.tables()[1], summary=T2.summary(), layout_of_table5=T2.table5()[1]),
    figure4=dict(what="line 397 of Part VI: phase and size against the unshifted cell, read end 42.864; and the alternative design", values=F4.tables()[2]),
    gap_over_all_states=dict(what="first minus second code over every held state run in both codes, read end 38.864: smallest, largest and every value; lists in the order of 'states' and 'points' (bias, clock, level or levels of bit 0 and bit 1)", **F4.all_states()[1]),
    third_program={str(n): load("raw_third_%d.json" % n) for n in (100, 200, 400)},
    small_signal=dict(first_99=load("small_first_99.json"), second_240=load("small_second_240.json"), second_240_without_drift_in_time=load("small_second_time_240.json")),
    section8=dict(table=load("section8_table.json"), second=load("section8_second.json"), second_more_amplitudes=load("section8_more.json"), second_small_amplitudes=load("section8_small.json"), first=load("section8_first.json")),
    comparisons_with_stored_rows=load("regress.json"), checks_of_the_method=load("method_checks.json"), places=PT.P,
    verdicts={v: sum(p["verdict"] == v for p in PT.P) for v in (PT.R, PT.H, PT.W, PT.O)}, data_files=hashes(),
    raw_files="raw_first_<cells>.json, raw_second_ghost_<cells>.json, raw_second_ghostp_<cells>.json, raw_second_x0_<cells>.json, raw_table2_*.json, raw_fig4_*.json hold every slot, every read end and every row")
J = clean(J); fn = os.path.join(HERE, "gap.json"); json.dump(J, open(fn + ".tmp", "w", encoding="utf-8"), indent=1, ensure_ascii=False, allow_nan=False); os.replace(fn + ".tmp", fn)
print("gap.json: %d bytes; empty parts: %s" % (os.path.getsize(fn), [k + "/" + str(m) for k in ("third_program", "small_signal", "section8") for m, v in J[k].items() if v is None] + [k for k in ("held", "ranges", "comparisons_with_stored_rows", "checks_of_the_method") if J[k] is None]))
print(J["verdicts"], len(PT.P)); json.load(open(fn, encoding="utf-8")); print("read back: ok")
