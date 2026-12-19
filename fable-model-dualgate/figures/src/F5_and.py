# F5 - AND = MAJ(a, b, FALSE): three waves add at the gate cell; the output takes the phase of the sum.
# Panel (a): the hardware in 3D (shared cell of fc5_common.cell3d); panel (b): the four input cases (round 1, unchanged).
# Sources: ha_jobs.py lines 27-38 (AND = MAJ(a, b, F)), ha_engine.py _link (inputs added at the destination clamp).
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc5_common as C
import fc5_gates as G
from fc5_common import COL, FS, LW, text

C.new_scene(2400, 2300, samples3d=True)
C.light3d()
C.panel_letter('a', 70, 50, 'AND: a majority of three with a constant FALSE')
yb = G.gate_3d(150, False, 'a AND b')
C.panel_letter('b', 70, yb + 80, 'The four input cases')
xs, yt = G.truth_table(170, yb + 180, False, 'AND')
text('AND = MAJ(a, b, FALSE): the sum is positive only when a and b are both TRUE.', 1200, yt + 70,
     FS['label'], COL['ink'], False, 'CENTER', 'CENTER')
C.finish('F5')
