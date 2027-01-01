#!/bin/bash
cd "$(dirname "$0")/.."
run() { python3 -X utf8 -I -W ignore scripts/pairread.py pkg=../../../../../fable-model-parametron "$@" > out/$TAG.txt 2>&1 ; }
TAG=a1_design_amps  run B=3000 amps=10,20,30,40,60 ton=8 tend=19 dph=0 out=out/a1_design_amps.json &
TAG=a2_p35_amps     run B=3000 amps=10,20,30,40,60 ton=8 tend=21 dph=10 pump=0.35 out=out/a2_p35_amps.json &
TAG=b1_m5_amps      run B=3000 m=5 amps=8,12,16,20 ton=8 tend=19 dph=0 out=out/b1_m5_amps.json &
TAG=b2_m5_p35_amps  run B=3000 m=5 amps=8,12,16,20 ton=8 tend=21 dph=10 pump=0.35 out=out/b2_m5_p35_amps.json &
wait
TAG=d1_common       run B=3000 amps=40 common=82 cph=90 ton=8 tend=19 dph=0 out=out/d1_common.json &
TAG=d2_common_p9    run B=3000 amps=40 common=82 cph=90 ton=8 tend=19 dph=9.4 out=out/d2_common_p9.json &
TAG=d3_common_m9    run B=3000 amps=40 common=82 cph=90 ton=8 tend=19 dph=-9.4 out=out/d3_common_m9.json &
TAG=e1_tau08_27     run B=3000 amps=27 tauw=0.8 ton=8 tend=19 dph=0 out=out/e1_tau08_27.json &
wait
TAG=c1_m5_tail      run B=24000 m=5 amps=22 ton=8 tend=17 dph=0 out=out/c1_m5_tail.json &
TAG=f1_ton5         run B=3000 amps=40 ton=5 tend=16 dph=0 out=out/f1_ton5.json &
TAG=f2_ton3         run B=3000 amps=40 ton=3 tend=14 dph=0 out=out/f2_ton3.json &
wait
echo done > out/jobs_a.done
