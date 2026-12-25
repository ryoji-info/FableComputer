# -*- coding: utf-8 -*-
"""Steps per half carrier period that the grid asks for at larger levels (lane C's designs may go to -0.50 ... +1.00); processor, a second."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cell2 as M
g = M.mirror(480)
for v in (-0.5, -0.2, 0.0, 0.4, 0.5, 0.8, 1.0):
    print("level %+.2f: steps needed with Si there %d, SoL and SoR there %d, all S gates there %d" % (v, g.m_need([dict(Si=v)]), g.m_need([dict(SoL=v, SoR=v)]), g.m_need([dict(Si=v, SoL=v, SoR=v)])))
