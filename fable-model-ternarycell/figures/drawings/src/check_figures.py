# check_figures.py - checks of the drawings F3, F4, F13 and F14 after a build.  Any Python 3 will do:
#     python check_figures.py [<folder that holds "model">] [<folder that holds Part VII's "model2" and "model3">]
# 1. fc8_data.json against the stored results it was made from (extract_data.py -check).
# 2. every number that is written in a picture (the texts are listed by the layout check, work\<figure>_layout.json) against the numbers that the
#    script took from fc8_data.json (work\<figure>_numbers.json), rounded as written.  What is left is compared with a list of numbers that are
#    words of the drawing (panel names, "1-THz", counts of what is drawn ...), each with its reason; anything else is reported.
# 3. the layout check: no problem; the lengths in the finished scenes; no overlap of two parts of one level.
# 4. no path of a computer, no user name and no leftover of another part in the scripts.
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(os.path.dirname(HERE), 'work')
FIGS = ('F3', 'F4', 'F13', 'F14')
bad = 0

r = subprocess.run([sys.executable, '-B', '-X', 'utf8', os.path.join(HERE, 'extract_data.py')] + sys.argv[1:] + ['-check'], capture_output=True, text=True, encoding='utf-8')
print(r.stdout.strip() or r.stderr.strip())
bad += r.returncode != 0

DATA = json.load(open(os.path.join(HERE, 'fc8_data.json'), encoding='utf-8'))['numbers']
# numbers in the pictures that are words of the drawing and no results: pattern in the text -> reason
WORDS = {
    'F3': {r'\b1-THz\b': 'the carrier', r'\(weight on all three gates\)|two arms': 'words', r'0\.85 / 0\.40 ps': 'the two friction times', r'^[+\u2212]?[01]$': 'weight or product (checked in the script against the reads of both codes)',
           r'input [+\u2212]1|weight [+\u2212]1|\u22121, 0 and \+1': 'weight, input, product', r'10 nm of height': 'scale bar', r'^100 nm$|^200 nm$': 'scale bar', r'heights enlarged 3\.5 times': 'ratio of the two scales of the drawing (6.02 / 1.72)'},
    'F4': {r'0\.40 ps': 'friction time of the example', r'4 rows of 8 cells': 'what is drawn', r'^5 \u00b5m$': 'scale bar', r'tap [1-4]\b|Tap 1': 'name of a tap', r'^[+\u2212]?[0-4]$': 'weight, product, count or a name on the read axis (checked in the script)',
           r'every input is \+1 or \u22121': 'the input', r'Heights in \(a\)|in the two codes|between two taps|two arms': 'words'},
    'F13': {r'\b1 and 3: out|2 and 4: back|after step 4': 'the four matrix steps of a block (steps_text)', r'1-THz|1 THz|1 Gbit/s|at 3 TB/s|100 W/cm|40 K|row of 16|clock line of 16 cells|0\.85 ps|0\.40 ps': 'conditions of the numbers, written in the keys of their sources'},
    'F14': {r'1-THz|1 THz|near 2 THz|32 k of context|0\.85 THz|0\.85 ps|for 16 cells|for 32 products|of 4 cells|from 4 cells|4 cells on a|[Tt]aps of [24]\b|5 valid counts': 'conditions of the numbers, written in the keys of their sources; 5 valid counts = the counts of 4 cells with one parity',
            r'\[28\]': 'number of the converter in the paper\'s list of references'},
}


def flat(v):
    if isinstance(v, bool) or v is None:
        return []
    if isinstance(v, (int, float)):
        return [float(v)]
    if isinstance(v, str):
        return []
    if isinstance(v, dict):
        return [q for w in v.values() for q in flat(w)]
    return [q for w in v for q in flat(w)]


for f in FIGS:
    p, q = os.path.join(WORK, f + '_layout.json'), os.path.join(WORK, f + '_numbers.json')
    if not (os.path.exists(p) and os.path.exists(q)):
        print('%s: not built yet' % f); bad += 1
        continue
    lay, used = json.load(open(p, encoding='utf-8')), json.load(open(q, encoding='utf-8'))
    for k, e in used.items():                                              # the build used the present data
        if DATA.get(k, {}).get('value') != e['value']:
            print('%s: built with another value of %s' % (f, k)); bad += 1
    vals = [(v * m, k) for k, e in used.items() for v in flat(e['value']) for m in (1.0, 1e-3, 1e3)]
    n_ok = n_word = 0
    left = []
    for b in lay['boxes']:
        s = b[0]
        t = s
        for pat in WORDS[f]:
            t, n = re.subn(pat, ' ', t)
            n_word += n
        for tok in re.findall(r'(?<![A-Za-z\d.])[+\u2212]?\d[\d,]*(?:\.\d+)?', t):
            num = float(tok.replace(',', '').replace('\u2212', '-').rstrip('.'))
            d = len(tok.split('.')[1]) if '.' in tok else 0
            step = 10.0 ** -d
            if ',' in tok and num >= 1000:                                 # 1,670: three digits that count
                step = 10.0 ** max(0, len(tok.replace(',', '')) - 3)
            if any(abs(abs(v) - abs(num)) <= 0.5000001 * step for v, k in vals):
                n_ok += 1
            else:
                left.append((tok, s))
    print('%s: %d numbers in the picture agree with a number that the script took from fc8_data.json, %d are words of the drawing, %d left' % (f, n_ok, n_word, len(left)))
    for tok, s in left:
        print('     LEFT %s in %r' % (tok, s))
    bad += len(left)
    sc = json.load(open(os.path.join(WORK, f + '_scale.json'), encoding='utf-8'))
    print('     layout: %d texts, smallest %s units, %d problems; %d lengths, largest difference %s nm; %d parts, %d overlaps' % (lay['n_texts'], lay['min_size'], len(lay['problems']), sc['lengths'], sc['largest_difference_nm'], sc['parts_checked_for_overlap'], len(sc['overlaps'])))
    bad += len(lay['problems']) + len(sc['overlaps']) + (sc['largest_difference_nm'] > 0.01)

if not DATA['pump_final']['value']:
    print('NOT FINAL: the pump lane\'s report and its result file do not belong together, or do not state what F13 and F14 show (see pump_final in extract_data.py)'); bad += 1
# the names to look for are asked from the computer when the check runs, so that they stand in no file, this one included
home = os.path.expanduser('~')
names = [os.path.basename(home)]
if os.path.normcase(HERE).startswith(os.path.normcase(home) + os.sep):
    names.append(os.path.relpath(HERE, home).split(os.sep)[0])             # the first folder below the home folder
files = [n for n in sorted(os.listdir(HERE)) if n.endswith(('.py', '.ps1', '.json', '.md'))]
for name in files:
    s = open(os.path.join(HERE, name), encoding='utf-8').read()
    for what, pat in [('a path of a computer', r'[A-Za-z]:[\\/]+[Uu]sers[\\/]')] + [('a name of this computer', re.escape(q)) for q in names if len(q) > 2]:
        n = len(re.findall(pat, s, re.I))
        if n:
            print('%s: %s (%d times)' % (name, what, n)); bad += 1
print('paths and names of this computer: %d files looked at, this one included' % len(files))
print('checks: %s' % ('all passed' if not bad else '%d findings' % bad))
sys.exit(1 if bad else 0)
