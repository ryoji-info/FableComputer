# -*- coding: utf-8 -*-
"""report9.py (lane arch, second sitting): REPORT.md = text (here, numbers from the result files) + tables of m1_9.py and collect9.py.
usage: PY_VENV -B -X utf8 report9.py"""
import json
import os
import re
import time

HERE = os.path.dirname(os.path.abspath(__file__))
J = lambda *a: json.load(open(os.path.join(HERE, *a), encoding="utf-8"))
RD = lambda *a: open(os.path.join(HERE, *a), encoding="utf-8").read()
X, M, E, C, T9 = J("out", "extra9.json"), J("out", "machine9.json"), J("error_model2.json"), J("out", "chips9.json"), J("out", "t_machine9.json")
PS = ("0.85", "0.40")
two = lambda f, s=" / ": s.join(f(t) for t in PS)
TK, LN = "less than one wrong read per token", "Part III's line"
pp = lambda t, tr=True, v="D4", w="held", g=TK: X["published_parts"]["%s, %s, %s, %s, %s ps" % (v, w, "trimmed" if tr else "no trim", g, t)]
V = {(r["version"], r["friction_ps"], r["trimmed"]): r["targets"] for r in M["M3_versions"]["rows"]}
sup = lambda t, tr=True, v="D4", g=TK: V[(v, t, tr)][g]["J_per_token_supply"]
card = lambda t, tr, g: next(r for r in M["M4_against_the_card"]["rows"] if r["against"].startswith("graphics card, 1.95") and r["friction_ps"] == t and r["trimmed"] == tr and r["target"] == g)["parts"]
saved = 5.668531648e9 * 32e-12
reads = 25598361600 * 2
heat = {(r["trimmed"], r["friction_ps"], r["target"]): r for r in M["M7"]["heat"] if r["version"] == "D4"}
hr = lambda t, s, tr=True: "{:,.0f} to {:,.0f}".format(min(heat[(tr, t, TK)]["tokens_per_s_that_the_heat_allows"][s].values()), max(heat[(tr, t, TK)]["tokens_per_s_that_the_heat_allows"][s].values()))
kv = X["KV_in_the_gates_J_per_token_32k"]; kt = X["KV_in_the_gates_times_dearer_than_the_traffic_saved"]
q = X["M1_numbers"]
tabs = RD("out", "tables9.md")
blocks = {}
for b in re.split(r"(?m)^(?=\*\*Table )", tabs):
    m = re.match(r"\*\*Table (\w+)", b)
    if m:
        blocks[m[1]] = b.strip() + "\n"
now = time.strftime("%d December %Y, %H:%M JST")
lim = M["M4_laws"]["value"]

def short(c):
    a, b = c.replace(" reads", "").split(" wrong of "); n = b.split(" ; ")
    return a + " of " + (n[0] + " each" if n[0] == n[1] else b)


cnt = lambda n, t, k, key="arms' own": next(c for c in E["versions"][n]["two_codes"] if c["friction_ps"] == float(t) and c["case"].startswith(key) and ("swapped" in c["case"]) == k)["count"]
SW = "; ".join("%s cells %s" % (k, two(lambda t: short(cnt(v, t, True)))) for k, v in (("4", "D4"), ("16", "D16")))
ua = lambda t, d: next(c for c in E["unequal_arms"]["counted"] if c["friction_ps"] == float(t) and c["K"] == 16 and c["decoding"] == d)["count"]
UP, UA = two(lambda t: short(ua(t, "plain"))), two(lambda t: short(ua(t, "parity")))
b2 = {c: json.load(open(os.path.join(HERE, "..", c, "result8_%s.json" % c), encoding="utf-8")) for c in ("first", "second")}
b2n = lambda c, t: next(k for k in next(x for x in b2[c]["sets"] if x["name"] == "B2-SG-" + {"0.85": "85", "0.40": "40"}[t])["per_K"] if k["K"] == 16)["tests"][0]
TB = two(lambda t: "%d ; %d of %d each" % (b2n("first", t)["wrong_plain"], b2n("second", t)["wrong_plain"], b2n("first", t)["reads"]))

TXT = f"""# Lane arch, second sitting: the machine arithmetic with the round's numbers

PLAN8.md, amendment A2. Made on 27 December 2026 from 17:00 JST by one subagent (Claude Opus 5.6); this form {now}.
Label of everything unless a line says otherwise: **design arithmetic (one program)**. Nothing is built. The language model was not run and its
weights were not downloaded. The first sitting's files (`arch\\`) are unchanged.

Words. Two values with a stroke are for friction times of 0.85 / 0.40 ps. "First ; second" are the two codes. A **product** is a ternary weight times an
8-bit activation, a **slot** 14.49 ps, a **tap** the place where a pair of mixers reads the two strips. **From the supply** counts 1-THz power at 0.2 % of the
supply, the best published source near 1 THz; **at the devices** counts it as delivered. **Trimmed** means that the longer arm of every cell has its own setting;
no holder for such a setting is known (lane physics). **The line** is Part III's pass line (42.5 dB), which allows 520,808 wrong reads per token with one bit per slot and 1.3 million with two. Energies are per token at 32 k of
context. Reader and mixer are those of lane physics (its reader A).

## 1. Answers

**Existing chips are better, and so is a graphics card.** With published parts the digital unit takes {two(lambda t: "%.1f" % pp(t)["J_per_token"])} J per token with a trim and {two(lambda t: "%.1f" % pp(t, False)["J_per_token"])} J
without one, for less than one wrong read per token. A whole graphics card takes 1.95 J (external, Part III), or 1.55 and 0.81 J for the new model (inferred). The best chip in
silicon that holds a language model beside its arithmetic takes about 0.05 J, scaled to this model (published, a maker's claim); the best measured one 0.20 J. The arms' clock alone,
behind a perfect reader, takes {two(lambda t: "%.3f" % X["ideal_reader"]["D4, held"][t]["clock_from_the_supply_J"])} J from the supply: as much as that whole chip, or more.

1. **The unit after the physics check (M3).** The row of 16 falls apart into four rows of 4, each with its own tap, and logic adds the four counts. A read then takes {two(lambda t: str(V[("D4", t, True)][TK]["slots"]))} slots
   ({two(lambda t: str(V[("D4", t, False)][TK]["slots"]))} without a trim), {two(lambda t: str(V[("D4", t, True)][LN]["slots"]))} at the line. Lane physics had 21 / 47 slots with four taps, because it added the four mixers' outputs before the decision; deciding at every tap
   costs {two(lambda t: "%.1f" % (sup(t, True, "D16 base band", "one in 10^9 reads") / sup(t, True, "D4", "one in 10^9 reads")))} times less energy (Table 3). The price: 6.4 billion taps with two mixers each, and 184 of Part III's 248 full adders stay. So the arms add only four cells.
2. **What costs is the oscillator power of the mixers:** {two(lambda t: "%.0f" % (100 * pp(t)["share_of_the_oscillators"]))} % of the sum from the supply. The converters take 0.08 J, the arms' clock {two(lambda t: "%.2f" % (V[("D4", t, True)][TK]["J_per_token_by_part"]["arms"] / 0.002))} J, the adders 0.0001 J (Table 4).
3. **Held, shared or swapped weights cost the same within 3 %.** Held weights save {saved:.2f} J of traffic per token. The reads cost {two(lambda t: "%.0f" % (sup(t) / saved))} times that. A read of 4 cells may cost {saved / reads * 1e12:.1f} pJ before the saving is used up; from the supply it costs
   {two(lambda t: "%.0f" % (sup(t) / reads * 1e12))} pJ. What differs is the number of readers: 6.4 billion held, some thousands swapped.
4. **Power bounds the speed, not the memory.** If the unit may draw what the card draws, 253 W, every form gives about {two(lambda t: "%.0f" % pp(t)["tokens_per_s_at_253_W"])} tokens per second (without a trim {two(lambda t: "%.0f" % pp(t, False)["tokens_per_s_at_253_W"])}); the card gives 130 (external) and 163 for the new model (whitepaper, p. 5). The 1,219 tokens per second
   that the memory would allow take {two(lambda t: "%.1f" % (sup(t) * 1218.85 / 1e3))} kW. A whole matrix cannot run at once: FFN gate and up together would take 71 / 73 MW from the supply (Table 5).
5. **Digital against analogue.** With this reader the digital version is both exact and the cheapest. Two bits per slot take {two(lambda t: "%.1f" % X["A2_over_D4_supply"][t])} times the energy, and without a trim they never reach less than one wrong read per token. One slot per activation would need 8,204 / 17,587 slots for the
   line by noise alone, and lane design's middle budget stops it at 34 / 33 dB (25 / 24 without a trim) at any read time.
   Behind a perfect reader the analogue versions would take less, 0.10 and 0.08 J against 0.13 / 0.16, but nearly all of that is memory traffic.
6. **The trim can go.** With taps of 4 the middle budget of lane design leaves less than 0.01 wrong reads per token without a trim, behind an ideal reader. A row of 16 decided as one count has about {two(lambda t: "{:,.0f}".format(float("%.2g" % next(b for b in E["whole_budget"]["rows"] if b["friction_ps"] == float(t) and b["tolerances"] == "middle" and b["trim"] == "no trim")["versions"]["D16"]["three periods"]["wrong_reads_per_token"])))}. The price is {two(lambda t: "%.1f" % (sup(t, False) - sup(t)))} J per token more with the published reader; the gain
   is 16 GB of settings that need no holder.
7. **The slow input costs no energy.** One common burst per nanosecond carries no data; the data only set the sign of each line in the pause, at 1 GBd. This is a proposal of this lane (design, inferred). Such a switch is not published at 1 THz either.
8. **What would have to be true (M4).** To equal the card's 1.95 J (trimmed, less than one wrong read per token), one of these alone would do: a source of {two(lambda t: "%.1f" % (100 * card(t, True, TK)["efficiency of the 1-THz source"]["alone"]))} % ({two(lambda t: "%.1f" % card(t, True, TK)["efficiency of the 1-THz source"]["factor_alone"])} times the best published), an oscillator power of {two(lambda t: "%.2f" % (1e3 * card(t, True, TK)["oscillator power per mixer"]["alone"]))} mW per mixer
   (published 1 to 2), or a reader {two(lambda t: "%.1f" % card(t, True, TK)["time per read"]["factor_alone"])} times faster at the same power. These are engineering that is not published. To equal the best chip, all outer parts together would have to improve
   {two(lambda t: "%.0f" % next(r for r in M["M4_against_chips"]["rows"] if r["against"].startswith("Taalas") and r["friction_ps"] == t and r["trimmed"])["parts"]["all outer parts of a read together"]["factor_alone"])} times (Table 6).
9. **What a law forbids.** A source above 100 %: without a trim at 0.40 ps no source could make the unit equal to that chip with today's mixers. A read shorter than one period of the wave (1 ps). Below that the laws leave room: a receiver at 290 K could read a tap of 4 in
   {two(lambda t: "%.2f" % lim[t]["thermal"]["tap of 4"]["shortest_read_ps_receiver_at_290_K"])} ps, 88 times faster than the published parts, and the arms' own noise allows one period (F {two(lambda t: "%.0f" % lim[t]["arms_noise"]["row of 4"]["F_one_period"])}). The heat that a tier can lose (0.7 to 2.7 W/cm² for 40 K)
   forbids 1,219 tokens per second with today's sources in the tiers: they would put {two(lambda t: "%.0f" % heat[(True, t, TK)]["at_1219_tokens_per_s"]["sources in the tiers"]["W_per_cm2_per_tier"])} W/cm² there. A published digital macro sets the harder limit: it does the whole ternary product for 0.05 to 0.10 mJ
   per token (scaled). The arms' clock at the gates takes {two(lambda t: "%.2f" % q["A13"]["arms_clock_at_the_gates_mJ"][t])} mJ even with a lossless source
   ({two(lambda t: "%.2f" % (1e3 * M["M3_what_taps_do"]["arms_clock_at_the_gates_slot_of_6_ps_J_per_token"][t]))} with slots of 6 ps, lane design), and the adders left behind the taps 0.13 mJ.
10. **Lane physics' sentence on the clock is right:** {two(lambda t: "%.3f" % X["ideal_reader"]["D4, held"][t]["clock_from_the_supply_J"])} J per token for the arms' clock with a perfect reader. It leaves out: the memory traffic (0.079 J held, 0.26 J swapped, both more than the clock); the host (0.005 J for its arithmetic
    alone); losses in switches (3 to 6 dB at 0.3 THz, a factor 2 to 4) and lines; that the 0.2 % belong to a source of 0.23 mW at 0.86 THz (in silicon at 1 THz 0.007 %: 1.3 / 2.1 J); a clock that stays on (1.39 times). At 0.40 ps a row of 16 also needs three periods per read,
    which fit into the same burst.
11. **Tiers (M7).** With the sources in the tiers the heat allows {hr("0.85", "sources in the tiers")} / {hr("0.40", "sources in the tiers")} tokens per second, with the sources outside {hr("0.85", "sources outside the stack")} / {hr("0.40", "sources outside the stack")}. But a 1-THz line loses 25 to 198 dB across a tier of 23 mm (1.1 to 8.6 dB per mm, published), so the sources cannot stay
    outside. The tap results may not leave their unit: they are 1,920 times the sums. With taps and held nodes counted, a unit needs 672 connections, a pitch of 0.73 µm (published 0.4 and 0.2), not 3.3.
12. **The traffic and the input (M6) are unchanged:** 5.67 GB per token, 91, 70 and 24 % of the traffic at 4 k, 32 k and 262 k. The author's "input data" are the 2.2 million activations per token; the KV cache is read by the attention. New: to hold the cache in the gates as trits is exact in
    the arithmetic but costs {two(lambda t: "%.0f" % kv["%s ps, trimmed" % t])} J per token at 32 k and saves 0.07 J of traffic, {two(lambda t: "%.0f" % kt["%s ps, trimmed" % t])} times too dear. Swapped weights at one slot per read stream at 3.5 Tbit/s into a unit, as lane physics says; with real reads at {two(lambda t: "%.2f" % X["swapped_stream_Tbit_s"]["%s ps, trimmed" % t])}.
13. **The error model (M2)** now rests on the two codes' counts and on the kinetic noise of hot arms (Tables 8, 8b, `error_model2.json`). Taps of 4 have F = 33.2 ; 34.3 / 24.2 ; 24.5 in the two codes and no wrong read of 4,096 each. Hot, they have 18.0 / 12.1 with a read of one period.

**What an arm adds, in one line.** Taps of 4 save {q["A13"]["adders_saved_mJ"]["taps_of_4"]:.3f} mJ of adding per token at 7 nm; even behind a perfect reader the clock for it takes {two(lambda t: "%.0f" % (q["A13"]["arms_clock_at_the_gates_mJ"][t] / 0.002))} mJ from the supply. Part VII's objection holds in full: the electronics around the arms could do the arithmetic themselves, for less.

### Against the plan's expectations and against other lanes

- **Expectation 8** holds more strongly than written: the unit takes {two(lambda t: "%.1f" % pp(t)["times_the_card_1_95"])} times the card's energy, not about the same.
- **Expectation 7** does not hold as written: four taps read a row of 16 in {two(lambda t: str(V[("D4", t, True)][TK]["slots"]))} slots, and pairs fit into one slot at 0.85 ps on the line ({V[("D2", "0.85", True)][LN]["slots_exact"]:.2f} of a slot).
- **Lane check (A3) and lane physics (P2)** say that two bits per slot in rows of 16 miss the line at 0.85 ps (39 and 37 to 41 dB). I get 44.4 dB by expectation and 44.5 dB from drawn reads: they stand on the line. With the middle budget they fail (Table 1, A3).
- **The first sitting** called one loading for 16 tokens "the better bargain" and gave 1.5 to 8.9 J for the reads. Both are overtaken (Section 4).
- **`RESULT_ROUND1.md`, "What one program each adds"**, says that with a perfect reader a row of 16 on one tap lasts 61 / 139 slots. That is lane physics' reader of published parts, not a perfect one.

## 2. Tables

{RD("out", "m1_table.md")}
{RD("out", "choices9.md")}
{blocks["2"]}
{blocks["2b"]}
{blocks["3"]}
{blocks["4"]}
{blocks["5"]}
{blocks["5b"]}
{blocks["6"]}
{blocks["7"]}
{blocks["8"]}
Counted beside it (first ; second code, 0.85 / 0.40 ps; in-model, two codes). Swapped weights, parity: {SW}. Arms whose lengths scatter by 1 %, no trim, 16 cells: nearest count {UP}, parity {UA}; 4 cells: no wrong read with either. Two bits per slot, 16 cells,
nearest count: {TB}. All sets and both noise levels are in `error_model2.json`.

{blocks["8b"]}
{blocks["9"]}
{blocks["10"]}
{blocks["11"]}
{blocks["12"]}
The table for the paper (M8) is in `FOR_THE_PAPER.md`.

## 3. Method

- **Reader** (`reader9.py`): lane physics' reader written again from its description; it repeats that lane's 48 slot counts, and its energies within 0.07 % (there the clock powers were rounded). Noise of the parts and of hot arms falls with the root of the read time; fixed errors do not.
- **Machine** (`machine9.py`): slots, energies by part, forms, requirements, traffic and tiers from the inputs listed with their sources under `inputs` in `result_arch2.json`. New against the first sitting: the clock energy per burst is 0.43 / 0.72 fJ (lane physics, the integral of the burst's window, 10.4 ps) in place of 0.48 / 0.80.
- **Host**: Part III's operation counts times published energies per operation at 7 nm. The arithmetic alone; moving data inside the host usually costs several times more (inferred). It is a lower bound.
- **Error model** (`make_error_model2.py`): counts from the two codes' result files; rates are normal estimates; decibels are the expectation of the error of every read, given its fixed error. Ten cases drawn through the first sitting's bit-exact path agree (rates within 1 %, decibels within 0.3).
- **What exists** (`chips9.py`): published numbers brought to one unit. (a) TOPS/W: one or two operations per multiply-accumulate, both ends given unless the source says which. (b) Digital bit-wise arithmetic goes with weight bits times activation bits; a ternary weight counts as 2 bits. (c) Analogue cells: no gain from a ternary weight.
  (d) Chips that ran a model: energy per token divided by the weights used per token, times 25.6 × 10^9, no factor for fewer bits (4-bit weights would need up to 2 times less as ternary ones). The scaling is mine (inferred).
- **Laws**: a receiver whose only noise is that of a matched resistance at 290 K gives F² = 4 P T / (k 290 K) for two strips; P is the power of one count into a resistance equal to the strip's reactance.
- Python 3.11.6, numpy 2.4.6, scipy 1.17.1 (PY_VENV), at most 2 threads, no card. Web reading for M5 and for the energies per operation only.

**Tests**

| test | result | passed |
|---|---|---|
| `reader9.py` against lane physics' stored table: 48 slot counts, 48 energies, 180 F | equal; within 7.2 × 10^-4; within 3.3 × 10^-16 | yes |
| 44 numbers of the machine, the error model and the chips by a second way with typed constants (`t_machine9.py`) | 44 of 44. The first run gave 43: I had typed one fixed error from memory | yes |
| closed forms against drawn reads, ten cases (`error_model2.json`, tests_of_the_closed_forms) | 10 of 10. Two earlier forms failed: digits taken as equally frequent in every place (3 dB off), places taken as independent with fixed errors (1 to 1.4 dB off); both replaced | yes |
| two bits per slot, drawn by a program of its own (`t_a2_drawn.py`): 3.84 million reads per case | 44.5 / 24.0 dB drawn, 44.4 / 23.6 dB expected (rows of 16, one period) | yes |
| lane check's numbers for one prompt (5,904 tokens/s, 30 %) | equal | yes |
| lane physics' 0.04 / 0.07 J | 0.0443 / 0.0732 J | yes |
| lane design's 26 / 25 dB for 1 % of scatter alone, one slot per activation | 25.9 / 24.6 dB | yes |
| normal estimate of the budget against lane design's counted rows with all errors at once (interim) | its F is 0.95 to 1.01 of its budget in 12 cases. In the loose class with a trim the tail is heavier: a chance of 0.14 in 4,096 reads where the budget says 4 × 10^-6. Its chosen unit run as a whole (interim, 17:36 JST; rows of 16, three periods, 353 K) has F 12.3 / 10.6 with the trim and 5.3 / 4.7 without, and no wrong parity read of 4,096 per case | yes; the loose class with a limit |

## 4. What changed against the first sitting

| item | first sitting | now | why |
|---|---|---|---|
| energy of the reads | 1.5 to 8.9 J (stage of 1 W, Part III's line) | {two(lambda t: "%.1f" % sup(t))} J from the supply, {two(lambda t: "%.2f" % V[("D4", t, True)][TK]["J_per_token_devices"])} J at the devices (less than one wrong read, trimmed) | lane physics' parts; the source's efficiency; findings A2, A6 |
| a row of 16 | one read of 14 to 43 / 29 to 91 slots | four reads of 4 cells, {two(lambda t: str(V[("D4", t, True)][TK]["slots"]))} slots | the strip is a line (A9) |
| noise of hot arms, F of a cell | 24 / 16 | 18 / 12 | kinetic noise (A3) |
| digital versions | "exact" | expected wrong reads per token | A1 |
| single cells | 504 full adders | 248 with the sign of the burst | A5 |
| two bits per slot, rows of 16 | 49 / 27 dB | 44 / 24 dB (one period), 77 / 41 (three); taps of 4 taken instead | new noise, expectation in place of a draw |
| one slot per activation | 22 / 18 dB | 19 / 15.5 dB; stopped by the fixed errors | new noise (A3, A14) |
| best form | "in between looks like the better bargain" | the energy is the same in all three; the number of readers decides | the oscillators cost more than all traffic |
| what bounds the speed | memory | power | the same |
| 16 tokens of one prompt | 87 % of the held rate | 30 % | A4 |
| area of the held version | 265 cm² | 356 cm² (space on all sides, because every tap ends) and 5.6 µm² per tap for its reader | taps |
| chip of the swapped version | 0.0013 mm² of sheet | 39 / 48 mm² for the heat of the devices | A11 |
| units, swapped, 369 tokens/s | 5 | {two(lambda t: str(q["A11"]["%s ps, trimmed" % t]["units"]))} back to back, 296 at one sign per ns | real read times |
| clock energy at the gates per token | 0.098 / 0.164 mJ | 0.089 / 0.146 mJ | the burst's window |
| pitch between tiers | 3.3 µm (lane physics) | 0.73 µm | taps, latches and strips counted |
| comparison with chips that hold their weights | missing | Table 9 | A13, M5 |

## 5. Not done

- **No circuit.** No mixer, amplifier, converter, switch or oscillator line was designed or simulated. The load of 0.5 fF per tap is an assumption of Part VII: at 2 fF a read takes {two(lambda t: "%.1f" % (M["M3_load_of_a_tap"]["value"]["%s ps, 2.0 fF" % t]["trimmed"] / M["M3_load_of_a_tap"]["value"]["%s ps, 0.5 fF" % t]["trimmed"]))} times as long. The amplifiers' powers are estimates of lane physics. The published mixers sit in waveguides; none has the 5.6 µm² of a tap.
- **The strip cut into four pieces** was not calculated as a field problem (what the ends see of each other).
- Losses between the source and the gates, the switches and the distribution of the clock are in no energy here. Drift of the receiver is not either.
- **Dead cells** (finding B1), errors that a clock line or a reader puts on many cells at once, real activations and real weights of the model (the 15 % of full-size digits in Table 1, A3, belong to Part III's synthetic activations).
- M5: the conference papers on macros were read as titles, abstracts or search excerpts (`sources.md` says which); conditions such as voltage and the share of switching bits are not known to me, and "operations" may mean one or two per product. Power of the hard-wired chip: from two writers, not from its maker.
- The two sittings on the graphics card were still running. From lane design I used its counted budget (17:22 JST) and its unit as a whole (17:36 JST), both interim, as a comparison only; from lane err no number.
- Hot arms with swapped weights, and two bits per slot with a trim in the hot arm, have no kinetic run.

## 6. Rule breaks

- **A PDF.** At about 17:08 JST I asked the web reader for an address that ended in a PDF. The tool stored the file by itself in the session's tool folder. I did not open it and asked for no such address again.
- One command had `Set-Location` in front of the program (17:18 JST).
- One heading in `notes.md` first carried a time that I had not read from the clock (17:20; it was 17:16). Corrected at once.
- A few throwaway scripts that only print files were written to the session's temporary folder and run from there. Nothing rests on them.
- In `first\\` and `second\\` I opened the two result files alone. In `design\\` and `err\\` I also read the notes of the running sittings, to see their state.
- No git command, nothing installed, no process left running, no other folder written to.

## 7. Files

`result_arch2.json` (every table and number, with the hashes of the inputs), `error_model2.json`, `FOR_THE_PAPER.md`, `sources.md`, `notes.md`; programs `reader9.py`, `machine9.py`, `unit9.py` (copy of `arch\\unit8.py`), `make_error_model2.py`, `t_a2_drawn.py`, `chips9.py`, `extra9.py`, `t_machine9.py`, `m1_9.py`, `collect9.py`, `paper9.py`, `report9.py`; their outputs in `out\\`.
"""
open(os.path.join(HERE, "REPORT.md"), "w", encoding="utf-8").write(TXT)
i = TXT.index("## 2. Tables")
print(TXT[:i]); print("length", len(TXT), "characters; answers", len(TXT[:i].split()), "words")
