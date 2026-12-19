# -*- coding: utf-8 -*-
"""build_tables.py -- every table of the half-adder runs, rebuilt from the stored results with the study's own readers:
ha/ha_tab.py (first code, rules R1 to R8 of ha/RUNLOG.txt) and va/va_sum.py (second code, on its stored *_tab.json files,
read rule va/READ_RULE.txt). The readers are imported or run as they are; nothing in ha/ or va/ is written.

usage: python build_tables.py            rebuilds the tables in memory and compares them with tables.md and tables.json
                                         (prints 'equal' or 'differs'), and compares its large-batch part with
                                         all_tables.json (the tables made in December 2026 with the same reader)
       python build_tables.py --write    writes tables.md and tables.json
Needs Python 3 and numpy. A few seconds."""
import contextlib
import io
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HA = os.path.normpath(os.path.join(HERE, '..', 'ha'))
VA = os.path.normpath(os.path.join(HERE, '..', 'va'))
sys.dont_write_bytecode = True
os.environ['HA_OUT'] = os.path.join(HA, 'res')
_argv = sys.argv
sys.argv = ['ha_tab.py', 'none']
sys.path.insert(0, HA)
import ha_tab as T          # noqa: E402
sys.argv = _argv

SMALL_HA1 = ['ha1_x0.85_f0', 'ha1_x0.95_f0', 'ha1_x1.05_f0', 'ha1x_x0.95_f0_s12', 'ha1x_x1.05_f0_s12', 'ha1_x0.95_f0_MC159_n2_2',
             'ha1_x0.95_f3', 'ha1_x0.85_f3b', 'ha1_x0.95_f3b', 'ha1_x1.05_f3b', 'ha1x_x1.05_f3b_s12',
             'ha3_sinf_x0.85_f0', 'ha3_sinf_x0.9_f0', 'ha3_sinf_x0.95_f0']
SMALL_PG = ['pg_x0.95', 'pg2_x0.95']
SMALL_ACC = ['acc0_x0.95', 'acc2_x0.95', 'acc3_x0.95', 'acc4_x0.95', 'acc5_x0.95_hold96', 'acc6_x0.95', 'acc7_L7.5_W4', 'acc7_L8.5_W4',
             'acc7_L8.5_W4_conf1', 'acc7_L8.5_W4_conf2', 'acc8_x0.95_latch96']
SCANS = ['r11_scan_x%.3f_f0' % (0.80 + 0.025 * k) for k in range(13)]
LARGE_HA1 = ['r11_ha1_x0.85_f0_s64', 'r11_ha1_x0.95_f0_s64', 'r11_ha1_x1.05_f0_s64', 'r11_ha1_x0.95_f3b_s64', 'r11_ha1_x0.95_f0_MC159_s16',
             'r11_ha1long_x0.95_f0', 'r11_dual_sinf_x0.85_f0_s64', 'r11_dual_sinf_x0.90_f0_s64', 'r11_dual_sinf_x0.95_f0_s64'] + SCANS
CHECK_HA1 = ['ha1_x0.95_f0']


def captured(f, *a, **k):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        r = f(*a, **k)
    return r, buf.getvalue()


def ha1_md(rows):
    return captured(T.print_ha1, rows)[1]


def build():
    md, js = [], {}
    md.append('# Tables of the half-adder runs\n')
    md.append('Rebuilt by `tables/build_tables.py` from the stored results; do not edit by hand. First code: read by `ha/ha_tab.py` under the rules '
              'R1 to R8 of `ha/RUNLOG.txt` (fixed 18 December 2026, 01:07:13 UTC). Second code: summaries by `va/va_sum.py` of the stored '
              '`va/va_circ_*_tab.json` files, read under `va/READ_RULE.txt`. Every number is in-model (one-dimensional cell model, ideal links, '
              'clamps and pump). Counts, not rates. "f1", "f2": first and second follower; "fan-out branch loss" 10 dB = the headline (all links 10 dB), '
              '13 dB = the split-loss variant (`f3b`: every gate input 13 dB; `f3`: the unbalanced first version, a circuit error of the study). '
              'The stored largest |u| is from t = 0; margin = 1 - largest |u| / 0.429.\n')
    T.RES = os.path.join(HA, 'res')
    small = T.ha1(SMALL_HA1)
    js['small_ha1'] = small
    md.append('\n## 1. First code, small runs (cloud processor, `ha/res`): the half adder\n')
    md.append(ha1_md(small))
    md.append('\n## 2. First code, small runs: the programmable gate\n')
    md.append(captured(T.pg, SMALL_PG)[1])
    md.append('\n## 3. First code, small runs: the accumulator (all scans and runs; `ha_tab.acc2`)\n')
    md.append('In job `acc6_x0.95` the column "pump during write" carries the register-to-gate loss / 100 (a grouping key only; ha/RUNLOG.txt, 02:34:11).\n\n')
    acc_s, txt = captured(T.acc2, SMALL_ACC)
    js['small_acc'] = acc_s
    md.append(txt)
    T.RES = os.path.join(HA, 'r11_out')
    large = T.ha1(LARGE_HA1)
    js['large_ha1'] = large
    md.append('\n## 4. First code, large batches (workstation, `ha/r11_out`): the half adder, the single layer and the depth scan\n')
    md.append(ha1_md(large))
    chk = T.ha1(CHECK_HA1)
    js['check_ha1'] = chk
    md.append('\n## 5. First code, large batches: the check job (the small run `ha1_x0.95_f0` again, on the graphics processor)\n')
    md.append(ha1_md(chk))
    md.append('\n## 6. First code, large batches: the programmable gate\n')
    md.append(captured(T.pg, ['r11_pg_x0.95_s32'])[1])
    md.append('\n## 7. First code, large batches: the accumulator\n')
    acc_l, txt = captured(T.acc2, ['r11_acc_x0.95_s32'])
    js['large_acc'] = acc_l
    md.append(txt)
    tabs = sorted(f for f in os.listdir(VA) if f.startswith('va_circ_') and f.endswith('_tab.json'))
    out = subprocess.run([sys.executable, '-B', os.path.join(VA, 'va_sum.py')] + tabs, cwd=VA, capture_output=True, text=True, check=True).stdout
    js['second_code_summary'] = out
    md.append('\n## 8. Second code (blind), all stored circuit runs: `va_sum.py` on the stored `*_tab.json`\n')
    md.append('Levels "min" are the lowest correct level in the second code\'s own unit (the level-1 cell of its plain row). Cell names: '
              'AND, c2, c3 = CARRY gate and its followers; XOR, s3, s4 = SUM gate and its followers; G, f2, f3 = programmable gate and followers; '
              'L = register; x3 = follower of the accumulator\'s XOR.\n\n```\n' + out + '```\n')
    return ''.join(md).replace('\r\n', '\n'), json.dumps(js, indent=1, sort_keys=True) + '\n'


def main():
    md, js = build()
    fmd, fjs = os.path.join(HERE, 'tables.md'), os.path.join(HERE, 'tables.json')
    if '--write' in sys.argv:
        open(fmd, 'w', encoding='utf-8', newline='\n').write(md)
        open(fjs, 'w', encoding='utf-8', newline='\n').write(js)
        print('written: tables.md (%d bytes), tables.json (%d bytes)' % (len(md.encode()), len(js.encode())))
    else:
        for f, t in ((fmd, md), (fjs, js)):
            old = open(f, encoding='utf-8', newline='').read() if os.path.exists(f) else None
            print('%s: %s' % (os.path.basename(f), 'equal' if old == t else ('missing' if old is None else 'differs')))
    ref = json.load(open(os.path.join(HERE, 'all_tables.json'), encoding='utf-8'))
    new = json.loads(js)
    for k_ref, k_new in (('ha1', 'large_ha1'), ('acc', 'large_acc')):
        same = json.dumps(ref[k_ref], sort_keys=True) == json.dumps(new[k_new], sort_keys=True)
        print('all_tables.json "%s" against the rebuilt "%s" (%d rows): %s' % (k_ref, k_new, len(new[k_new]), 'equal' if same else 'DIFFERS'))


if __name__ == '__main__':
    main()
