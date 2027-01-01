Cloud research on Part IV's pumped RTD pair ([the name of a channel is left out]), packed 27 Dec 2026 JST.

rtd-pair/working-notes.md   the cloud task's full notes: "Assess an RTD pair between arms as Part VII's gain"
rtd-pair/runs-rtd/          pair alone, seeded by one arm's read (pairread.py around Part IV's fdtd3.PairFabric;
                            second_read.py around the package's fourth code; latch.py, latch_static.py; table.py), with out/
rtd-pair/runs-joint/        kinetic arm and pair stepped together (joint.py, a1.py one unit, b1.py pair on the next gate,
                            pool.py, table2.py, tests v13.py and t_repro.py), with out/ and the final table out/table2.txt
sweep/working-notes.md      the cloud task's notes: "Sweep around 1 THz against Part VII's Section 9.6" (Part V's pump on the cell)

Every figure is the cloud task's claim, to check before relying. The scripts take the public repository's packages
(fable-model-parametron, and model3/physics of Part VII's package) by path; they were run on Linux with Python 3.13,
numpy, and for the joined model torch and scipy.
