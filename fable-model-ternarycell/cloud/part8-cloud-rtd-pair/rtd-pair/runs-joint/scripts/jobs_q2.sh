#!/bin/bash
# after the 0.85 ps noise rows: the next-gate design's first look (P2 off), then the one-unit design's calibration at 0.40 ps
cd "$(dirname "$0")/.."
while [ ! -f out/jobs_a85.done ]; do sleep 10; done
export FC_THREADS=4 OMP_NUM_THREADS=4
python3 -X utf8 -W ignore scripts/b1.py pas 0.85 out/b85 m=1,2,4 lam=0,1 alpha=0.535 > out/b85_pas.txt 2>&1
python3 -X utf8 -W ignore scripts/b1.py pas 0.85 out/b85h m=1,2,4 lam=0,1 alpha=0.535 held=1 > out/b85h_pas.txt 2>&1
python3 -X utf8 -W ignore scripts/a1.py cal 0.40 out/a40 m=2,4,8 > out/a40_cal.txt 2>&1
echo done > out/jobs_q2.done
