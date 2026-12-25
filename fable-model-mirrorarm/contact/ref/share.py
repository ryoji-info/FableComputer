# -*- coding: utf-8 -*-
"""Keeps this subagent within its share of two heavy processes: gate(files) waits while a job of this subagent holds the graphics processor and one of the given result files is still missing
(the run that writes it is then still going)."""
import json
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
LOCK = os.path.join(HERE, "..", "common", "gpu.lock")


def gate(*files):
    waited = 0
    while True:
        try:
            tag = json.load(open(LOCK, encoding="utf-8")).get("tag", "")
        except Exception:                                            # noqa   (no lock, or being written just now)
            tag = ""
        if not tag.startswith("ref_") or all(os.path.exists(os.path.join(HERE, f)) for f in files):
            return waited
        time.sleep(5)
        waited += 5
