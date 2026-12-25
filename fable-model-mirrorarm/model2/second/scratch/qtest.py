# -*- coding: utf-8 -*-
"""Plumbing test of drive3.py for a quarter cell (sets_extra.json, for stage B): one noise-free pair and one noisy pair of a set that is no design (drift 0.03, clock 0.03, law G); stored in scratch, not in rows"""
import sys, os, json; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import drive3 as D, numpy as np
D.OUT = os.path.join(D.HERE, "scratch", "rows_test")
st = dict(name="QTEST", S=99, kind="quarter", arm="quarter", law="G", friction="85", friction_ps=0.85, tau=3.4359, J=0.03, R=0.0, clocks=[0.03], nominal=0.03, lengths=[136.056, 85.29, 136.056], levels={"Ss": [-0.2, 0.4]}, clock={"T": 1.0}, form="P", gc=0.0, lc=0.0, kappa=0.45)
S = {"QTEST": st}; rows = D.rows_of(st, "tune", 0, 0.03) + D.rows_of(st, "tune", 1, 0.03)[:2]
f = D.batch("qtest", rows, S); r = json.load(open(f))["rows"]; print([(x["lost"], round(x["umax"], 4), x["Z"][3][1], x["Z_ends"]["left"][3][1]) for x in r]); print("estimate", D.estimate(rows, S))
