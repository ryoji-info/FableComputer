#!/bin/bash
cd "$(dirname "$0")/.."
C=../../../../../fable-model-parametron/independent/fourth_code/rebuild_t1y
python3 -X utf8 -I -W ignore scripts/second_read.py code=$C B=3000 amps=20,40 ton=8 tend=19 dph=0 out=out/second_design.json > out/second_design.txt 2>&1 &
python3 -X utf8 -I -W ignore scripts/second_read.py code=$C B=3000 amps=20,40 ton=8 tend=21 dph=10 pump=0.35 out=out/second_p35.json > out/second_p35.txt 2>&1 &
python3 -X utf8 -I -W ignore scripts/second_read.py code=$C B=3000 m=5 amps=12,20 ton=8 tend=19 dph=0 out=out/second_m5.json > out/second_m5.txt 2>&1 &
wait
python3 -X utf8 -I -W ignore scripts/pairread.py pkg=../../../../../fable-model-parametron B=40000 m=5 amps=28 ton=8 tend=16 dph=10 pump=0.35 out=out/c2_m5_tail28.json > out/c2_m5_tail28.txt 2>&1 &
python3 -X utf8 -I -W ignore scripts/second_read.py code=$C B=3000 amps=40 ton=8 tend=19 dph=0 dt=0.00725 seed=9100 out=out/second_design_halfdt.json > out/second_design_halfdt.txt 2>&1 &
python3 -X utf8 -I -W ignore scripts/pairread.py pkg=../../../../../fable-model-parametron B=3000 amps=40 ton=8 tend=19 dph=0 dt=0.00125 seed=77 out=out/a3_design_halfdt.json > out/a3_design_halfdt.txt 2>&1 &
wait
echo done > out/jobs_b.done
