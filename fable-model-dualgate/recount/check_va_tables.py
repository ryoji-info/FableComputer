# -*- coding: utf-8 -*-
"""check_va_tables.py -- reads every stored circuit result of the second code again with its own table reader
(va/va_tab.py, read rule va/READ_RULE.txt) and compares the new table with the stored va/va_circ_<tag>_tab.json.
va_tab.py writes its table next to the result it reads, so each result is first copied into a new temporary folder;
nothing is written in the package, and the temporary folder is removed at the end. Needs Python 3 and numpy.

usage: python check_va_tables.py"""
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
VA = os.path.normpath(os.path.join(HERE, '..', 'va'))
tmp = tempfile.mkdtemp(prefix='va_tab_check_')
n = same_bytes = same_content = 0
try:
    for f in sorted(glob.glob(os.path.join(VA, 'va_circ_*_tab.json'))):
        res = f[:-len('_tab.json')] + '.json'
        dst = os.path.join(tmp, os.path.basename(res))
        shutil.copyfile(res, dst)
        subprocess.run([sys.executable, '-B', os.path.join(VA, 'va_tab.py'), dst], check=True, capture_output=True)
        a = open(f, 'rb').read()
        b = open(dst[:-5] + '_tab.json', 'rb').read()
        n += 1
        same_bytes += a.replace(b'\r\n', b'\n') == b.replace(b'\r\n', b'\n')
        ok = json.loads(a) == json.loads(b)
        same_content += ok
        print('%-40s %s' % (os.path.basename(f), 'equal' if ok else 'DIFFERS'))
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print('%d tables read again: %d equal in content, %d equal byte for byte (line ends aside)' % (n, same_content, same_bytes))
