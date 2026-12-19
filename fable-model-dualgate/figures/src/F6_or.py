# F6 - OR = MAJ(a, b, TRUE): the same gate cell, the constant line changed. The constant is the program bit.
# Sources: ha_jobs.py lines 29 and 64-77 (programmable gate MAJ(a, b, P), P a driven source cell), report 25.1 point 4.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc5_common as C
import fc5_gates as G
from fc5_common import COL, FS, LW, text, line, rect

C.new_scene(2400, 2720, samples3d=True)
C.light3d()
C.panel_letter('a', 70, 50, 'OR: the same hardware with a constant TRUE')
y3 = G.gate_3d(150, True, 'a OR b')      # round 2: the 3D view of F5(a); only the bit of the reference line differs
C.panel_letter('b', 70, y3 + 80, 'The four input cases')
xs, yb = G.truth_table(170, y3 + 180, True, 'OR')
text('OR = MAJ(a, b, TRUE): the sum is positive when a or b (or both) is TRUE.', 1200, yb + 70,
     FS['label'], COL['ink'], False, 'CENTER', 'CENTER')
# (c) the reference line as a program bit
y0 = yb + 150
C.panel_letter('c', 70, y0, 'The reference line is a program bit P')
yy = y0 + 130
text('MAJ(a, b, P):', 170, yy, FS['body'], COL['ink'], True, 'LEFT', 'CENTER')
C.bit_chip(770, yy, False, w=200)
text('P = FALSE  \u2192  the gate is an AND', 900, yy, FS['body'], COL['ink'], False, 'LEFT', 'CENTER')
yy2 = yy + 100
C.bit_chip(770, yy2, True, w=200)
text('P = TRUE   \u2192  the gate is an OR', 900, yy2, FS['body'], COL['ink'], False, 'LEFT', 'CENTER')
text('P is a source cell driven like any input, in every slot; the hardware is the same.', 170, yy2 + 100,
     FS['label'], COL['mid'], False, 'LEFT', 'CENTER')
C.finish('F6')
