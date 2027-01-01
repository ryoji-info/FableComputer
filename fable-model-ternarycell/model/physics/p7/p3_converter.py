# -*- coding: utf-8 -*-
"""P3 (physics check of round 3): can published converters tell the levels of one read?  Arithmetic.
A converter with E effective bits and full scale FS (peak to peak) has an rms error FS / (2^E sqrt(12)).  Behind a mixer the levels are n + 1 values with the step 2 M; the margin of a level is M.
 full scale that the reader needs:
  "along the axis" : reference phase right, only the axis is converted: FS = (n + 1) 2 M (the levels and half a step on both sides)
  "whole wave"     : both quadratures, or a receiver in front of the mixer that must not be driven too far: FS = 2 |Z|max
  "whole wave, common part taken away": FS = 2 n M, as large as along the axis (n + 1) 2 M
 margin over the converter's error F = M / rms.  Wrong decisions per read about erfc(F / sqrt 2): F = 5: 6e-7 ; 6: 2e-9 ; 7: 2.6e-12.
Converters (sources.md): 36 GS/s 3.8 bits (4) ; 35 GS/s 3.7 bits, full scale 0.24 V (3) ; 128 GS/s 4 bits (2) ; 90 GS/s 5.7 / 5.2 bits (1) ; 225 / 240 / 258 GS/s front end 5 / 4 / 3 bits, 0.6 V (5).
Then the voltage gain between strip and converter, and the power of n comparators if one takes what a comparator of source 2 takes with its share of everything (1.25 W for two converters of 31 comparators) or 14 mW (source 8, 20 GHz).
usage: python p3_converter.py     printed: p3_converter.out ; written: p3_converter.json"""
import json
import math
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
rd = json.load(open(os.path.join(HERE, "p3_reader.json")))
fld = {(r["strip_nm"], r["n"], r["gap_nm"], r["load_fF"]): r for r in json.load(open(os.path.join(HERE, "p2_field.json")))}
out = []
er = lambda F: math.erfc(F / math.sqrt(2))
need = lambda F, FS_over_M: math.log2(F * FS_over_M / math.sqrt(12))
for ps in ("0.85", "0.40"):
    for name, r in rd[ps].items():
        print("=== %s ps, %s" % (ps, name))
        for n in ("2", "3", "7"):
            k = int(n)
            p = r[n]["plain"]
            M, Z = p["margin"], p["largest_size"]
            fs = {"along the axis": 2 * (k + 1), "whole wave": 2 * Z / M, "whole wave, common part taken away": 2 * (k + 1)}
            s = "   %d levels:" % (k + 1)
            for nm in ("along the axis", "whole wave"):
                F = {e: 2 ** e * math.sqrt(12) / fs[nm] for e in (3.0, 3.7, 4.0, 5.0, 5.2)}
                out.append(dict(friction=ps, arm=name, n=k, scale=nm, full_scale_in_margins=fs[nm], F_by_effective_bits=F, wrong_by_effective_bits={e: er(v) for e, v in F.items()}, bits_needed_for_F_5_and_7=[need(5, fs[nm]), need(7, fs[nm])]))
                s += " %s: full scale %.1f M, F with 3 / 3.7 / 4 / 5 / 5.2 bits " % (nm, fs[nm]) + " / ".join("%.1f" % v for v in F.values()) + ", bits needed for F = 5 and 7: %.1f and %.1f |" % (need(5, fs[nm]), need(7, fs[nm]))
            print(s)
D = {"0.85": 0.5556, "0.40": 0.3747}
print("voltage: levels of n arms A85S as to be built on one strip, behind an ideal multiplier (2/pi) or a mixer with 9.25 dB loss ; gain to fill 0.24 V and 0.6 V peak to peak")
for ps in ("0.85", "0.40"):
    for n in (2, 3, 7):
        for c in (0.2, 0.5):
            st = D[ps] * fld[(46, n, 0.0, c)]["mV_per_unit_of_the_sum"]
            span = st * (n + 1) * 10 ** (-9.25 / 20)
            out.append(dict(friction=ps, n=n, load_fF=c, step_mV=st, span_behind_the_mixer_mV=span, gain_to_0p24_V=240 / span, gain_to_0p6_V=600 / span))
            print("   %s ps, n %d, %.1f fF: step %.1f mV on one strip, span of the %d levels behind the mixer %.1f mV, gain %.0f (%.0f dB) and %.0f (%.0f dB)" % (ps, n, c, st, n + 1, span, 240 / span, 20 * math.log10(240 / span), 600 / span, 20 * math.log10(600 / span)))
# comparators whose thresholds stand exactly between the levels: the steps of the converter itself (quantisation) are then no error; what is left of the published error: 4^-E - 4^-N (N nominal bits)
print("thresholds placed between the levels, so the converter's own steps do not count: rms = FS sqrt(4^-E - 4^-N) / sqrt(12), FS = (n + 1) 2 M")
for nm, N, E_ in (("source 3, 4 bits nominal, 3.7 effective", 4, 3.7), ("source 4, 4 bits, 3.8", 4, 3.8), ("source 2, 5 bits, 4.0", 5, 4.0), ("source 5, taken as 5 bits nominal, 4.0", 5, 4.0), ("source 1, 8 bits, 5.2", 8, 5.2)):
    Fs = [math.sqrt(12) / (2 * (k + 1)) / math.sqrt(4 ** -E_ - 4 ** -N) for k in (2, 3, 7)]
    out.append(dict(thresholds_between_the_levels=nm, F_3_4_8_levels=Fs, wrong=[er(v) for v in Fs]))
    print("   %s: F %.1f / %.1f / %.1f for 3 / 4 / 8 levels, wrong decisions %.0e / %.0e / %.0e" % (nm, *Fs, *[er(v) for v in Fs]))
pc = 1.25 / 62 * 1e3
print("power: %.0f mW per comparator of source 2 with its share of clock and logic, 14 mW for the comparator of source 8: 2 / 3 / 7 thresholds %.0f / %.0f / %.0f mW and %.0f / %.0f / %.0f mW" % (pc, 2 * pc, 3 * pc, 7 * pc, 28, 42, 98))
print("wrong decisions per read, both sides: F = 3.5 %.1e, 4 %.1e, 5 %.1e, 6 %.1e, 7 %.1e" % tuple(er(v) for v in (3.5, 4, 5, 6, 7)))
json.dump(dict(rows=out, comparator_mW=[pc, 14]), open(os.path.join(HERE, "p3_converter.json"), "w"), indent=1)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
