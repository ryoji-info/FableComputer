# -*- coding: utf-8 -*-
"""g_chainplan.py: writes card\\chain.json (the order of the card jobs that g_chain.py runs) without a byte-order mark.
Second subagent of lane err's second sitting, 27 December 2026 (first form 17:08, order by worth 17:19).
usage: PY_VENV -B -X utf8 g_chainplan.py
Order (the task's order of worth: G1, G1b, G2, G3 with D1 first, G4): the two larger networks and the full-precision twin; D1 of G3
on both; the clean base of the old networks and the twin; the fast new cases of G1c; D3 (d) from the first step (seed 1); D2 and the
rest of D3 on both; the fixed cases of G1c for D16 and A8; the cases on both; a second seed of D3 (d); the other fixed cases."""
import os, json

HERE = os.path.dirname(os.path.abspath(__file__)); CARD = os.path.join(HERE, "card")
S10 = "0.07795672083058999"           # sigma_cell of 10 dB on lane arch's nominal scale (common8.sigma_of_db(10))


def train(name, *a, tries=12):
    return dict(name="train_" + name, tag="err_train", args=["g_train.py", name] + list(a) + ["minutes=7", "total_minutes=45"], done=dict(file="card\\%s.log" % name, text="%s end" % name), tries=tries)


def pack(name, out=None, which="best"):
    out = out or name
    return dict(name="pack_" + out, tag="err_pack", cpu=True, args=["g_pack.py", name, out, which], done=dict(file="card\\net\\%s_pack.json" % out, text="sha256"), tries=2)


def ev(net, label, parts, minutes="7", tries=10):
    return dict(name="eval_%s_%s" % (net, label), tag="err_eval", args=["g_eval.py", net, minutes] + parts, done=dict(file="card\\eval_%s_%s.out" % (net, label), text="all parts done"), tries=tries)


def g1b(part, tries=5):
    txt = {"all": "ALL DONE", "196": "PART 196 DONE"}.get(part, "PART %s DONE" % part.upper())
    return dict(name="g1b_" + part, tag="err_g1b", args=["g_g1b2.py", "7", part], done=dict(file="card\\g1b_%s.out" % part, text=txt), tries=tries)


D1 = ["base", "floor64", "rates", "analogue", "pass", "single", "layers"]
steps = [
    dict(name="g1b196", tag="err_g1b", args=["g_g1b2.py", "7", "196"], done=dict(file="card\\g1b196.out", text="PART 196 DONE"), tries=4),
    dict(name="evaltest", tag="err_evaltest", args=["g_eval.py", "ternary", "5", "store=evaltest_ternary", "draws=2", "base", "pass", "single", "last", "cases"], done=dict(file="card\\evaltest.out", text="all parts done"), tries=1),
    train("t6x384", "D=384", "L=6", "H=6", "FF=768"), pack("t6x384"),
    train("t8x512", "D=512", "L=8", "H=8", "FF=1024"), pack("t8x512"),
    train("f8x512", "D=512", "L=8", "H=8", "FF=1024", "ternary=0"), pack("f8x512"),
    ev("t8x512", "D1", D1), ev("t6x384", "D1", D1),
    ev("ternary", "base", ["base"]), ev("full", "base", ["base"]), dict(ev("f8x512", "base", ["base"]), skip=True),
    dict(g1b("fast"), skip=True),          # run on the processor with one thread by g_cpujobs.py (18:01), beside the card jobs
    # from 18:22 the card is shared by three lanes: short steps run together in one job (g_multi.py); the single steps stay in the
    # list (skip) so that g_multi.py finds their arguments
    dict(name="multi_d3_1", tag="err_multi", args=["g_multi.py", "7.5", "train_t4c1", "pack_t4c1_last", "pack_t4c1_best", "train_t4a1", "pack_t4a1_last", "pack_t4a1_best"], done=dict(file="card\\multi_d3_1.out", text="MULTI DONE"), tries=6),
    dict(name="multi_e1", tag="err_multi", args=["g_multi.py", "7.5", "d3all_1", "eval_t6x384_D2D3"], done=dict(file="card\\multi_e1.out", text="MULTI DONE"), tries=6),
    ev("t8x512", "D2D3", ["floor64", "where", "last", "inside", "dead"]),
    # 18:46: the cases of the larger networks before the second seed (the task names them; the second seed is extra): first the reads
    # and A8 cases of both networks in one job, then the second seed, then the fixed cases
    dict(name="multi_cr", tag="err_multi", args=["g_multi.py", "7.5", "eval_t6x384_creads", "eval_t8x512_creads"], done=dict(file="card\\multi_cr.out", text="MULTI DONE"), tries=6),
    dict(name="multi_d3_2", tag="err_multi", args=["g_multi.py", "7.5", "train_t4c2", "pack_t4c2_last", "train_t4a2", "pack_t4a2_last"], done=dict(file="card\\multi_d3_2.out", text="MULTI DONE"), tries=6),
    dict(name="multi_e2", tag="err_multi", args=["g_multi.py", "7.5", "d3all_2", "g1b_d16"], done=dict(file="card\\multi_e2.out", text="MULTI DONE"), tries=8),
    dict(name="multi_e3", tag="err_multi", args=["g_multi.py", "7.5", "eval_t6x384_cases"], done=dict(file="card\\multi_e3.out", text="MULTI DONE"), tries=8, skip=True),
    dict(ev("t6x384", "creads", ["cases_reads"]), skip=True), dict(ev("t8x512", "creads", ["cases_reads"]), skip=True),
    dict(train("t4c1", "seed=1"), skip=True), dict(pack("t4c1", "t4c1_last", "last"), skip=True), dict(pack("t4c1", "t4c1_best", "best"), skip=True),
    dict(train("t4a1", "seed=1", "noise=a8", "level=" + S10), skip=True), dict(pack("t4a1", "t4a1_last", "last"), skip=True), dict(pack("t4a1", "t4a1_best", "best"), skip=True),
    dict(name="d3all_1", tag="err_d3", args=["g_d3all.py", "7", "t4c1_last", "t4a1_last", "t4c1_best", "t4a1_best"], done=dict(file="card\\d3all_1.out", text="D3ALL DONE"), tries=6, skip=True),
    dict(ev("t6x384", "D2D3", ["floor64", "where", "last", "inside", "dead"]), skip=True),
    dict(train("t4c2", "seed=2"), skip=True), dict(pack("t4c2", "t4c2_last", "last"), skip=True),
    dict(train("t4a2", "seed=2", "noise=a8", "level=" + S10), skip=True), dict(pack("t4a2", "t4a2_last", "last"), skip=True),
    dict(name="d3all_2", tag="err_d3", args=["g_d3all.py", "7", "t4c2_last", "t4a2_last"], done=dict(file="card\\d3all_2.out", text="D3ALL DONE"), tries=6, skip=True),
    dict(g1b("d16"), skip=True),          # these three on the processor with one thread (g_cpuseq.py, from 18:16)
    # 19:30: the steps after multi_e3 are skipped so that the chain ends in time for the report (the weekly limit may end near 21:00)
    dict(ev("t6x384", "cases", ["cases"]), skip=True), dict(ev("t8x512", "cases", ["cases"], tries=14), skip=True),
    dict(ev("ternary", "dead", ["dead"]), skip=True),
    dict(name="g5", tag="err_g5", args=["g_g5.py", "7"], done=dict(file="card\\g5.out", text="G5 DONE"), tries=4, skip=True),
    dict(g1b("all"), skip=True),
    dict(ev("t6x384", "rest", ["cases_rest"], tries=14), skip=True), dict(ev("t8x512", "rest", ["cases_rest"], tries=20), skip=True),
]
for s in steps:
    s["out"] = s["name"] + ".out"
json.dump(dict(what="card jobs of lane err's second sitting, run in this order by g_chain.py (second subagent; written by g_chainplan.py)", steps=steps), open(os.path.join(CARD, "chain.json"), "w", encoding="utf-8"), indent=1)
print([s["name"] for s in steps])
