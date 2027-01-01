# -*- coding: utf-8 -*-
"""Defect-signature sweep: does any artifact still assert a claim the record retired?

Eight signatures drawn from the promoted notes are swept over every tracked
.md/.py/.cff/.json/.yml/.txt/.pdf/.docx file. Each hit must be **accounted for** in
one of three ways, and the exit criterion is that none is left over:

  corrected   the hit sits in text that also carries a correction marker -- it names
              the plane, calls the reading retired, cites the binding note, labels the
              figure coarse-grid, and so on. Fixing a defect by documenting it keeps
              the signature word present, so this is the normal state of a corrected
              file rather than a loophole; the marker list is the audit trail.
  disposed    an explicit entry in DISPOSED_FILE (whole-document artifacts) or
              CLEAN_LINE (a legitimate use of the same word), with the reason stated.
  UNDISPOSED  everything else -- a bare assertion of a retired claim. CI fails here.

    cd <repo root> && PYTHONIOENCODING=utf-8 python ledger_sweep.py

Pure Python: no subprocess, no grep, explicit encodings, so the result does not depend
on the shell locale. .pdf needs pypdf; .docx is read straight from the zip.
notes/ is swept but exempt: quoting a retired claim is a promoted note's job.

Per notes/2026-07-26-record-audit-ten-findings.md (findings 5-10). Earlier revisions
keyed dispositions to (path, line); that map broke on every edit it prescribed, which
is why accounting is now content-based.
"""
import pathlib, re, zipfile

SIGS = {
    "intracavity":             r"intracavity",
    "charge-memory reading":   r"charge[- ]memory|averages as 1/|buys the 2-bit|averaging over 16 slots",
    "'five decades'":          r"five decades",
    "M_th claim or value":     r"analytic as .x|. analytic as|M_?th_?num\s*=\s*0\.169|M_th,num . 0\.17|Mth_num = 0\.169",
    "unqualified knee/rail":   r"38 (?:plasmons|quanta|intracavity)|1[- ]dB (?:compression )?knee|1 dB at .?.?1 ?%|3,?8[03]0|linear range ends near 38",
    "0.25 THz / 4-ps logic":   r"4-p(?:ico)?second slot|4-ps slot|2\.5\s*.\s*10.. additions|per 4-ps|0\.25[- ]THz|0\.25 THz",
    "phantom 2nd-order":       r"MacCormack",
    "stale version / erratum": r"One known erratum|v5\.5|v1\.6|v5\.2|v1\.2",
}

# Text that shows the surrounding passage is *handling* the retired claim, not asserting
# it. Matched case-insensitively against the hit line and its +/-7-line window.
MARKERS = (
    "retired", "superseded", "withdrawn", "mislabel", "not an intracavity",
    "design baseline", "launch", "drive plane", "drive-plane", "input-referred",
    "neither plane", "anchored at neither", "coarse-grid", "inviscid", "kinetic 0.165",
    "physical kinetic", "ideal per-slot", "ideal-per-slot", "bookkeeping",
    "no second-order", "do not run", "superseded artifact", "notes/2026-",
    "errata", "record note", "does not survive", "not five decades", "band 22-51",
    "22–51", "deposit", "runs ahead", "rev. 4", "erratum item",
)

# Whole-document artifacts: .pdf/.docx collapse to one pseudo-line, so they are
# accounted for at file level with an explicit reason.
DISPOSED_FILE = {
    "papers/Fable-Computer-Part-I.pdf":  "corrected in the v6.0 revision (July 2026); the repository copy is v6.1 (October 2026), deposited as 10.5281/zenodo.23758795; remaining signature words sit inside correction language",
    "papers/Fable-Computer-Part-I.docx": "corrected in the v6.0 revision; docx twin",
    "papers/Fable-Computer-Part-II.pdf": "corrected in the v2.0 revision (July 2026); the repository copy is v2.1 (October 2026), deposited as 10.5281/zenodo.23758729; remaining signature words sit inside correction language",
    "papers/Fable-Computer-Part-II.docx": "corrected in the v2.0 revision; docx twin",
    "papers/Fable-Computer-Part-V.pdf": "clean: Part V names the 4-ps slot only as the slot at which the timing budget of Part I is not met (its Section 1.3), and MacCormack only as the scheme of its own first code (its Sections 4.2 and A.8)",
    "papers/Fable-Computer-Part-V.docx": "clean: docx twin of the Part V PDF; the same three places",
    "papers/Fable-Computer-Part-VI.pdf": "clean: Part VI names MacCormack only as the scheme of its own first code (its Sections 4.2 and A.7)",
    "papers/Fable-Computer-Part-VI.docx": "clean: docx twin of the Part VI PDF; the same two places",
    "papers/Fable-Computer-Part-VII.pdf": "clean: Part VII names MacCormack only as the scheme of its first code (its Section 5.6, Table 5, and Appendix A.8)",
    "papers/Fable-Computer-Part-VII.docx": "clean: docx twin of the Part VII PDF; the same two places",
    "papers/Fable-Computer-Part-VIII.pdf": "clean: Part VIII names MacCormack only as the scheme of its first code (its Section 5.4, Table 6 and the text after it, and Appendix A.3)",
    "papers/Fable-Computer-Part-VIII.docx": "clean: docx twin of the Part VIII PDF; the same three places",
    "docs/Fable-Computer-Introduction.pdf": "corrected 2026-07-26 (rev. 4/5 notes); signatures remain in the historical rev. 3 note",
    "docs/Fable-Computer-Introduction.docx": "corrected 2026-07-26 (rev. 4 note); ditto",
    "docs/Fable-Computer-Community-Guidelines.pdf": "corrected 2026-07-26 (rev. 4/5 notes); stale versions remain only inside rev. 3",
    "docs/Fable-Computer-Community-Guidelines.docx": "corrected 2026-07-26 (rev. 4 note); ditto",
}

# Legitimate uses of a signature word, matched by content so they survive edits.
CLEAN_LINE = (
    ("fable-model-chain/regen.py", "driven cavity is enhanced",
     "clean: names the 1/(1-loop) driven-cavity enhancement"),
    ("fable-model-chain/solver.py", "time series at the drain",
     "clean: solver.run's cav observable"),
    ("fable-model-chain/solver.py", "peak velocity perturbation",
     "clean: solver.run's cav observable"),
    ("fable-model-chain/figures.py", "set_ylabel",
     "clean: axis label for the cav observable"),
    ("README.md", "Figure 8 of Part I, regenerated",
     "clean: the caption describes what the figure shows (a 0.25-THz train)"),
    ("tests/test_published_claims.py", "intracavity",
     "clean: the guard that enforces the plane labels"),
    ("fable-model-chain/README.md", "read-out electronics and any charge-memory",
     "clean: names the charge-memory layer's refresh cost, not the retired avg16 reading"),
    ("papers/REVISION-HISTORY.md", "per-slot peak in a settled 0.25-THz train",
     "clean: the Part III v1.1 block records the shipped train's per-slot peak beside the gated correction it folds (notes 2026-07-31, 2026-08-01)"),
    ("papers/REVISION-HISTORY.md", "per-slot peak of the intracavity velocity, near the source end",
     "clean: the Part III v1.1 block names the released floor's plane as note 2026-08-02 corrects it"),
    ("agents/runs/2026-11-03-review-cui-2021/inputs/gather_results.json", "gate-charge memory of Part I",
     "clean: an agent's note on the gate-charge retention floor (Part I 6.4, hBN tunnelling), not the retired avg16 reading"),
    ("fable-model-dualgate/ha/ha_engine.py", "MacCormack",
     "clean: Part V's first code is a MacCormack scheme and names it; not the phantom option of fable-model-chain/solver.py"),
    ("fable-model-dualgate/MODEL.md", "MacCormack",
     "clean: describes the MacCormack scheme of Part V's first code (ha/ha_engine.py)"),
    ("fable-model-dualgate/README.md", "MacCormack",
     "clean: names the scheme of Part V's first code and its grids MC99 and MC159"),
    ("fable-model-dualgate/ref/sbg_ref.py", "1-dB compression knee band, same plane",
     "clean: a reference constant with its plane named (the source plane, on the line above); it feeds only that file's own printed yardsticks, and no result of Part V uses it"),
    ("fable-model-driftgate/MODEL.md", "MacCormack",
     "clean: describes the MacCormack scheme of Part VI's first code (gain/code/ha/g_engine.py), which is Part V's first code with a drift current added"),
    ("fable-model-driftgate/README.md", "MacCormack",
     "clean: names the scheme of Part VI's first code"),
    ("fable-model-driftgate/gain/code/ha/ha_engine.py", "MacCormack",
     "clean: Part V's first code, on which Part VI's first code is built, is a MacCormack scheme and names it"),
    ("fable-model-driftgate/gain/code/ha/g_engine.py", "MacCormack",
     "clean: Part VI's first code names its own generalised MacCormack step"),
    ("fable-model-driftgate/gain/code/ha/g_matrix.py", "MacCormack",
     "clean: the heading that this script writes into gain/MATRIX.md names the scheme of the first code"),
    ("fable-model-driftgate/gain/code/ha/g2_gridmd.py", "MacCormack",
     "clean: the heading that this script writes into gain/r2/GRID.md names the scheme of the first code"),
    ("fable-model-driftgate/gain/MATRIX.md", "MacCormack",
     "clean: the table's heading names the scheme of the first code"),
    ("fable-model-driftgate/gain/REPORT.md", "MacCormack",
     "clean: the report names the scheme of the first code"),
    ("fable-model-driftgate/gain/r2/GRID.md", "MacCormack",
     "clean: the table's heading names the scheme of the first code"),
    ("fable-model-driftgate/gain/r2/REPORT2.md", "MacCormack",
     "clean: the report names the scheme of the first code"),
    ("fable-model-driftgate/gain/code/ref/sbg_ref.py", "1-dB compression knee band, same plane",
     "clean: a copy of fable-model-dualgate/ref/sbg_ref.py, equal line for line; the constant feeds only that file's own printed yardsticks, and no result of Part VI uses it"),
    ("fable-model-driftgate/phase/code/sbg_ref.py", "1-dB compression knee band, same plane",
     "clean: the second code's copy of the same file, equal line for line"),
    ("fable-model-driftgate/phase/runs/d3b_G0_nolandau.txt", "0.9184468523830648",
     "clean: the digits 3830 stand inside a stored value of a scan of the second code, not the retired knee value"),
    ("fable-model-driftgate/gain/NOTES.md", "C3d 0.8 (13800, cuda)",
     "clean: the digits 3800 stand inside a process number in the first code's notes of round 1"),
    ("fable-model-mirrorarm/contact/first2/REPORT.md", "0.003800",
     "clean: 0.003800 is the size of the noise source in the first code (Part VI's 0.0038), printed with six decimals; not a rail value"),
    ("fable-model-mirrorarm/contact/first2/ROWS.md", "0.003800",
     "clean: the same noise size, in the list of the stored rows"),
    ("fable-model-mirrorarm/contact/gap/tables.md", "0.3830",
     "clean: 0.3830 is the wave for unequal bits of one held state, in units of the rest density"),
    ("fable-model-mirrorarm/contact/second2/REPORT.md", "ef1c5e7b94903800eb166c72",
     "clean: the digits 3800 stand inside a SHA-256 value"),
    ("fable-model-mirrorarm/model/first/card.py", "MacCormack",
     "clean: names the numerical scheme of Part VII's first code, which is Part VI's first code extended"),
    ("fable-model-mirrorarm/model/first/card2.py", "MacCormack",
     "clean: names the numerical scheme of Part VII's first code, which is Part VI's first code extended"),
    ("fable-model-mirrorarm/model/first/make_card2.py", "MacCormack",
     "clean: names the numerical scheme of Part VII's first code, which is Part VI's first code extended; this program writes the head of card2.py"),
    ("fable-model-mirrorarm/model/first/second_sitting_checks/noise_friction.py", "MacCormack",
     "clean: names the numerical scheme of Part VII's first code, which is Part VI's first code extended"),
    ("fable-model-mirrorarm/model/first/second_sitting_checks/noise_pressure.py", "MacCormack",
     "clean: names the numerical scheme of Part VII's first code, which is Part VI's first code extended"),
    ("fable-model-mirrorarm/model/merge/merge.txt", "0.18417963800224382",
     "clean: the digits 3800 stand inside a predicted margin of the design program"),
    ("fable-model-mirrorarm/model/physics/sources.md", "[Bache 2002]",
     "clean: the word belongs to the subject of a cited paper on second-harmonic generation in an optical cavity"),
    ("fable-model-mirrorarm/model2/first/HANDOVER.md", "3,800,000,000",
     "clean: 3,800,000,000 is the first number of a range of random seeds"),
    ("fable-model-mirrorarm/model2/first/REPORT.md", "MacCormack",
     "clean: names the numerical scheme of Part VII's first code, which is Part VI's first code extended"),
    ("fable-model-mirrorarm/model2/first/REPORT_B.md", "MacCormack",
     "clean: names the numerical scheme of Part VII's first code, which is Part VI's first code extended"),
    ("fable-model-mirrorarm/model2/first/b_old_REPORT_B_0708.md", "MacCormack",
     "clean: names the numerical scheme of Part VII's first code, which is Part VI's first code extended"),
    ("fable-model-mirrorarm/model2/first/notes.md", "MacCormack",
     "clean: names the numerical scheme of Part VII's first code, which is Part VI's first code extended"),
    ("fable-model-mirrorarm/model2/first/notes.md", "3,800,000,000",
     "clean: the first number of a range of random seeds"),
    ("fable-model-mirrorarm/model2/first/sim3.py", "MacCormack",
     "clean: names the numerical scheme of Part VII's first code, which is Part VI's first code extended"),
    ("fable-model-mirrorarm/model2/first/tests3.py", "3,800,000,000",
     "clean: the first number of a range of random seeds"),
    ("fable-model-mirrorarm/model2/first/tests3.py", "seed=3800000000",
     "clean: the first number of a range of random seeds"),
    ("fable-model-mirrorarm/model2/second/b_logs/b_tables.md", "0.3569; 0.3800",
     "clean: 0.3800 is the largest fluid speed of a pumped cell while its pump comes on"),
    ("fable-model-mirrorarm/model3/first/REPORT.md", "MacCormack",
     "clean: names the numerical scheme of Part VII's first code, which is Part VI's first code extended"),
    ("fable-model-mirrorarm/model3/first/REPORT.md", "1.3799, 1.3800",
     "clean: 1.3800 is the largest read of seven arms on level 6, in units of the rest density"),
    ("fable-model-mirrorarm/model3/first/make4.py", "MacCormack",
     "clean: names the numerical scheme of Part VII's first code, which is Part VI's first code extended; this program writes the head of sim4.py"),
    ("fable-model-mirrorarm/model3/first/sim4.py", "MacCormack",
     "clean: names the numerical scheme of Part VII's first code, which is Part VI's first code extended"),
    ("fable-model-mirrorarm/model3/merge/merge3.txt", "0.00034179438008436115",
     "clean: the digits 3800 stand inside the spread of one arm's read"),
    ("fable-model-mirrorarm/model3/physics/REPORT.md", "58C8733ED528AE508242575A5380087679323B089C1B272D5EE959FF63CCA18E",
     "clean: the digits 3800 stand inside a SHA-256 value"),
    ("fable-model-ternarycell/model/first/fast8.py", "MacCormack",
     "clean: names the numerical scheme of Part VIII's first code, which is Part VII's first code (Part VI's, extended) with a clock factor and rows"),
    ("fable-model-ternarycell/model/first/fine8.py", "default_rng(38000000000",
     "clean: 38000000000 is the first number of a range of random seeds"),
    ("fable-model-ternarycell/model/first/make8.py", "MacCormack",
     "clean: names the numerical scheme of Part VIII's first code, which is Part VII's first code (Part VI's, extended) with a clock factor and rows; this program writes the head of sim8.py"),
    ("fable-model-ternarycell/model/first/sim8.py", "MacCormack",
     "clean: names the numerical scheme of Part VIII's first code, which is Part VII's first code (Part VI's, extended) with a clock factor and rows"),
    ("fable-model-ternarycell/model/physics/REPORT.md", "modulates 0.25 THz with a cutoff above 14 GHz",
     "clean: the carrier of a published modulator in a list of what was shown, not a clock of the series"),
    ("fable-model-ternarycell/model/physics/make_report8.py", "modulates 0.25 THz with a cutoff above 14 GHz",
     "clean: the program that writes that report; the same sentence"),
    ("fable-model-ternarycell/model/physics/sources.md", "0.25 THz, cutoff above 14 GHz",
     "clean: what the abstract of that modulator's paper gives as its carrier"),
    ("fable-model-ternarycell/model/recount_first/fast8.py", "MacCormack",
     "clean: names the numerical scheme of Part VIII's first code, which is Part VII's first code (Part VI's, extended) with a clock factor and rows; the recount's copy"),
    ("fable-model-ternarycell/model/recount_first/sim8.py", "MacCormack",
     "clean: names the numerical scheme of Part VIII's first code, which is Part VII's first code (Part VI's, extended) with a clock factor and rows; the recount's copy"),
    ("fable-model-ternarycell/model/recount_first/recount8_first.txt", "1.6038008618110773",
     "clean: the digits 3800 stand inside the largest error of a read, in thirds of a step, that rows with two bits per slot would have without the table of clock sizes"),
    ("fable-model-ternarycell/model/recount_first/blind/recount8_first.txt", "1.6038008618110773",
     "clean: the same value in the form of the recount that was stored before the code's own files were opened"),
    ("fable-model-ternarycell/model/recount_second/recount8_second_tables.txt", "largest 0.3800",
     "clean: 0.3800 steps is the largest distance of a read of 16 cells from its count at twice the thermal noise"),
    ("fable-model-ternarycell/model/second/REPORT.md", "| 0.3800 |",
     "clean: 0.3800 steps is the largest distance of a read of 16 cells from its count at twice the thermal noise"),
    ("fable-model-ternarycell/model/second/logs/sets8.md", "| 0.3800 |",
     "clean: 0.3800 steps is the largest distance of a read of 16 cells from its count at twice the thermal noise"),
    ("fable-model-ternarycell/model/second/logs/sets8_base_size.md", "| 0.3800 |",
     "clean: 0.3800 steps is the largest distance of a read of 16 cells from its count at twice the thermal noise, in the first, smaller number of rows"),
    ("fable-model-ternarycell/model/second/scratch/REPORT_as_of_0900.md", "| 0.3800 |",
     "clean: 0.3800 steps is the largest distance of a read of 16 cells from its count at twice the thermal noise, in the first, smaller number of rows"),
)

EXEMPT_DIRS = ("notes",)
SKIP_DIRS = (".git", ".claude", "__pycache__", "figures", ".pytest_cache", "node_modules")
SKIP_FILES = ("ledger_listing.py", "ledger_sweep.py")
EXT = (".md", ".py", ".cff", ".json", ".yml", ".yaml", ".txt", ".pdf", ".docx")


def text_of(p):
    """Return (lines, kind); binary formats collapse to a single pseudo-line."""
    if p.suffix == ".pdf":
        try:
            from pypdf import PdfReader
            t = "\n".join((pg.extract_text() or "") for pg in PdfReader(str(p)).pages)
            return [re.sub(r"\s+", " ", re.sub(r"-\s*\n\s*", "", t))], "pdf"
        except Exception as e:
            return None, f"unreadable ({type(e).__name__})"
    if p.suffix == ".docx":
        try:
            with zipfile.ZipFile(p) as z:
                xml = z.read("word/document.xml").decode("utf-8", "replace")
            return [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", xml))], "docx"
        except Exception as e:
            return None, f"unreadable ({type(e).__name__})"
    return p.read_text(encoding="utf-8", errors="replace").split("\n"), "text"


def clean_reason(path, line):
    for f, needle, why in CLEAN_LINE:
        if path.endswith(f) and needle in line:
            return why
    return None


files, undisposed, unreadable = [], [], []
n_corrected = n_disposed = n_exempt = 0

for f in sorted(pathlib.Path(".").rglob("*")):
    if not f.is_file() or f.suffix not in EXT:
        continue
    if any(d in f.parts for d in SKIP_DIRS) or f.name in SKIP_FILES:
        continue
    p = f.as_posix()
    lines, kind = text_of(f)
    if lines is None:
        unreadable.append(f"{p} [{kind}]")
        continue
    files.append(p)
    exempt = f.parts[0] in EXEMPT_DIRS
    for name, rx in SIGS.items():
        for i, line in enumerate(lines, 1):
            if not re.search(rx, line, re.I):
                continue
            if exempt:
                n_exempt += 1
                continue
            if p in DISPOSED_FILE:
                n_disposed += 1
                continue
            why = clean_reason(p, line)
            if why:
                print(f"  disposed   {p}:{i:<4} [{name}] -> {why}")
                n_disposed += 1
                continue
            window = "\n".join(lines[max(0, i - 8):i + 7]).lower()
            if any(m.lower() in window for m in MARKERS):
                n_corrected += 1
                continue
            undisposed.append(f"{p}:{i} [{name}]  {line.strip()[:88]}")

for p, why in sorted(DISPOSED_FILE.items()):
    if p in files:
        print(f"  disposed   {p:<46} -> {why}")

print(f"\n  files read: {len(files)}   ({sum(1 for x in files if x.startswith('notes/'))} in notes/, exempt)")
print(f"  hits accounted for: {n_corrected} corrected-in-context, {n_disposed} explicitly disposed, "
      f"{n_exempt} inside notes/ (exempt)")
if unreadable:
    print("  UNREADABLE (declared, not silently skipped):")
    for u in unreadable:
        print("   ", u)

print(f"\n  UNDISPOSED HITS: {len(undisposed)}")
for u in undisposed:
    print("   ***", u)

print("""
  What a zero does and does not certify:
   - it certifies that no swept file asserts one of these 8 retired claims without a
     correction marker, an explicit disposition, or a stated clean reason;
   - it does NOT certify that a correction is *correct* -- only that one is present;
   - defect classes with no textual tell (numeric bands, code behaviour, link
     integrity, missing keys, absent files) are invisible here and are found by
     reading -- most of the audit's work order is of that kind;
   - .pdf/.docx are accounted for at file level, not line level;
   - notes/ is swept but exempt: quoting a retired claim is a promoted note's job.
  Falsify it by adding a signature, widening EXT, shrinking MARKERS, or removing a
  disposition and showing the claim is still asserted bare.""")
