# -*- coding: utf-8 -*-
"""Dry run of c2_tables.py with the made-up arm of c2_fake.py; writes only into c2_dry\\.  Written 24 December 2026."""
import c2_common
import c2_fake
import c2_tables

c2_fake.use(c2_common, c2_tables)
c2_tables.runner = lambda: (c2_fake.run, "")
c2_tables.make("make"); c2_tables.make("strip"); c2_tables.zero(); c2_tables.cases(); c2_tables.show()
