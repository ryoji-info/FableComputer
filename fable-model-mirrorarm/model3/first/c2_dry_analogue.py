# -*- coding: utf-8 -*-
"""Dry run of c2_analogue.py with the made-up arm of c2_fake.py; writes only into c2_dry\\ (needs c2_dry_tables.py first).  Written 24 December 2026."""
import sys
import types

import c2_analogue
import c2_common
import c2_fake

c2_fake.use(c2_common, c2_analogue)
sys.modules["card4"] = types.SimpleNamespace(run=c2_fake.run)
c2_analogue.plan()
c2_analogue.run(["Q3:0.85", "Q3:0.40", "Q2:0.85:w0.7m_cor", "Q2:0.40:w0.7p_unc", "Q3n:0.85", "Q3S:0.40", "Q1:0.85", "Q1:0.40"])
c2_analogue.count()
