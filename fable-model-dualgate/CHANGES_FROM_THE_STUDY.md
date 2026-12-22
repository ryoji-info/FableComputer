# Changes from the study

**No file of the study was changed.** The 219 files in `ha/`, `va/` and `ref/` are byte-for-byte copies of the study's
files of the same name and relative place (SHA-256 compared file by file after copying, 219 of 219 equal). Line ends
were kept as they are in the study. In the repository the `.json` files among them are stored gzip-compressed
(`README.md`, "How the results are stored"); unpacked, they are the study's bytes again, and `STORED.sha256` lists the
SHA-256 of each (`python unpack.py --check`). The hashes of the files as stored are in `MANIFEST.sha256`. Everything
else in the package (`README.md`, `MODEL.md`, `PROVENANCE.md`, this file, `unpack.py`, `MANIFEST.sha256`,
`STORED.sha256`, `recount/`, `tables/`, `figures/`) was written for the package on 19 December 2026 and is not a file
of the study. Nor is anything in `source_end/`, which was added on 23 December 2026 (`source_end/README.md`); the first seven
of the files just named were changed on that day to go with it.

The package therefore differs from the study only by what it leaves out:

| left out | why | what a reader loses |
|---|---|---|
| all run logs (`*.log`) and checkpoints | the logs end with local paths; checkpoints are working files | nothing that the results need; `PROVENANCE.md` gives steps, device and run time from the logs |
| `ha/ha_cells.py` | carries absolute paths of the study; it wrote `ha/cc_cells.json` (included) from an earlier cell table, adding the single-layer entry | the script that wrote the cell table; `va/va_cell.py` computes the same cells from the closed form (`MODEL.md`, section 2) |
| `ha/ha_q.sh` | queue script of the cloud machine, with absolute paths | nothing numerical |
| `ha/R11_JOBS.txt` | names a private branch | the list of the large-batch jobs; the jobs themselves are in `ha/r11_jobs` and the runner in `ha/ha_r11.py` |
| `ha/ha_xcheck.py` | needs the predecessor engine of the study (`lg`), which is not part of this package | the regression against the predecessor (cannot be repeated from the package) |
| the shell scripts of `va/` (`lanes.sh`, `va_job.sh`, `va_cwjob.sh`, `va_watch.sh`) | queue scripts of the cloud machine, with absolute paths | nothing numerical |
| `va/STAGE1_VALUES_at_close.copy.md` | a byte-identical duplicate of `va/STAGE1_VALUES.md` | nothing |
| `va/va_circ_*_tab.txt` (16 files) | printed screen output of `va_tab.py`; four of them print a local path | nothing: the same tables are in `va/va_circ_*_tab.json` and are rebuilt by `recount/check_va_tables.py` |
| the second code's configuration files of runs that were never started (15 files `va/cfg_va_*.json` without a result) | not used by any result | nothing |
| (not a removal) `c_k.json` | `va_h_core.py` reads it in two functions (`ktab`, `hlayout`) that the circuits do not call; the study's `va/` folder does not hold it either (it lies in other folders of the study) | nothing for the stored circuits; those two functions fail if called |
| `ref/sbg_ref.out.txt` | printed output of `ref/sbg_ref.py` | nothing: `python ref/sbg_ref.py` prints it |
| all other folders of the study (its predecessors, its reports, its material folder) | not used by the paper's results, or private | the regression of each code against its predecessor (named in the README as not repeatable) |

Files that are kept unchanged although they name things outside the package (they are left as they are, because a
change would break the byte-for-byte copy):

- `ha/RUNLOG.txt` mentions temporary test folders and a folder of cloud logs of the study;
- `va/TASK.md` and `va/STAGE1_VALUES.md` name folders and earlier packages of the study (for example `study/vg/...`);
- comments in the code name earlier packages of the study by their letters (LG, CC, VV, T2, VB, VG, H, D).
None of these is needed to run anything in the package.
