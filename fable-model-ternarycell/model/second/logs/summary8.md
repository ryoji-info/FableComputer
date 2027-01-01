| set | step | F of one cell: tuning rows; test reads | F of 16 cells: test reads (expected by the plan) | wrong of the reads of 16 cells, noise scale 1; 2 | wrong of the reads of 64 cells, scale 1 | works up to | arm rows (lost) |
|---|---|---|---|---|---|---|---|
| R-SG-85 | 0.5735 | 33.4; 34.0 (parity 66.8; 67.9) | 8.61 (parity 17.23) (8.1) | 0 plain, 0 parity of 1024; 0 plain, 0 parity of 512 | 0 plain, 0 parity of 256 | K = 64 | 3328 (0) |
| R-SG-40 | 0.3980 | 25.7; 24.9 (parity 51.4; 49.9) | 6.23 (parity 12.47) (5.8) | 0 plain, 0 parity of 1024; 0 plain, 0 parity of 504 | 2 plain, 0 parity of 256 | K = 64 | 3328 (2) |
| R-OO-85 | 0.5735 | 34.2; 32.9 | 8.17 (8.1) | 0 of 1024; 0 of 512 | 0 of 256 | K = 64 | 3328 (0) |
| R-OO-40 | 0.3980 | 24.4; 23.5 | 5.86 (5.8) | 0 of 1024; 0 of 486 | 1 of 256 | K = 32 | 3328 (2) |
