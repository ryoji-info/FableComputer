# -*- coding: utf-8 -*-
"""check_seal.py -- the seal of the second code's blind values. The second code closed its blind stage on
18 December 2026 at 09:45:31 UTC by saving va/STAGE1_VALUES.md and recording the file's SHA-256 in its report,
before it opened the first code's report. This script computes the SHA-256 of the package's copy and compares it
with the value recorded then (quoted below from the second code's report, which is not part of the package).

usage: python check_seal.py"""
import hashlib
import os

RECORDED = '07053d671f43884aa13884eebf56a2cc32f902b427b87482e9b890a0882e24ad'
f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'va', 'STAGE1_VALUES.md')
h = hashlib.sha256(open(f, 'rb').read()).hexdigest()
print('SHA-256 of va/STAGE1_VALUES.md: %s' % h)
print('recorded at the close of the blind stage: %s' % RECORDED)
print('SEAL HOLDS' if h == RECORDED else 'SEAL BROKEN: the file differs from the one that was sealed')
