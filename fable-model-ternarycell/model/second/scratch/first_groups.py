# -*- coding: utf-8 -*-
"""The first two tuning groups with noise of R-SG-85 with tiles of 32 and of 16 rows: which is faster under the load of the other lanes?  The rows are rows of the set and are stored as such.  first_groups.py <group> <rows per tile>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import arms8 as A, drive8 as D
g, per = int(sys.argv[1]), int(sys.argv[2]); f = D.fname("R-SG-85", "tune1", g)
print(A.one_job((f, D.group_rows("R-SG-85", "tune1", g), "f4", dict(set="R-SG-85", part="tune1", group=g), dict(per=per))))
