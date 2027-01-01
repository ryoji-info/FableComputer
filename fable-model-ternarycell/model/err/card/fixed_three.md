# Fixed errors on the three networks (KL +- sd over 20 patterns; top byte changed)

Label: a small ternary network (one program); three small networks trained on the series' own papers. Rounded reads: 4 windows (512 positions); A8: 8 windows (1,024). Small network: first sitting (processor) or this sitting (`card\g1b_cases.jsonl`); larger: this sitting (`card\eval_<net>.jsonl`).

| case | 4 x 256 | 6 x 384 | 8 x 512 |
|---|---|---|---|
| D16 0.85 ps arms 0.5 % unequal, no trim | 0 +- 0; 0.00 % | 0 +- 0; 0.00 % | - |
| D16 0.85 ps arms 2.0 % unequal, no trim | 0.0023 +- 0.0001; 2.27 % | 0.0017 +- 0.0003; 2.03 % | - |
| D16 0.40 ps arms 2.0 % unequal, no trim | 0.0097 +- 0.0006; 5.01 % | 0.0068 +- 0.0009; 3.96 % | - |
| D16 0.85 ps budget middle, no trim | 5.4e-05 +- 4e-06; 0.51 % | 3.4e-05 +- 4e-06; 0.28 % | - |
| D16 0.85 ps budget middle, trimmed | 0 +- 0; 0.00 % | 0 +- 0; 0.00 % | - |
| D16 0.85 ps code first, set U | 1e-05 +- 8e-06; 0.11 % | 1.1e-05 +- 7e-06; 0.15 % | - |
| D16 0.40 ps code first, set U | 6e-05 +- 4e-06; 0.45 % | 3.5e-05 +- 3e-06; 0.39 % | - |
| D16 0.85 ps code second, set U | 1.9e-05 +- 1e-05; 0.16 % | 2e-05 +- 7e-06; 0.21 % | - |
| D16 0.40 ps code second, set U | 5.8e-05 +- 5e-06; 0.57 % | 3.5e-05 +- 5e-06; 0.32 % | - |
| D16 0.85 ps arms 2.0 % unequal, no trim, kinetic hot noise | 0.003 +- 0.0003; 2.77 % | 0.002 +- 0.0002; 2.36 % | - |
| D16 0.40 ps arms 2.0 % unequal, no trim, kinetic hot noise | 0.013 +- 0.001; 5.56 % | - | - |
| A8 0.85 ps arms 0.5 % unequal, no trim | 0.005 +- 0.0003; 3.26 % | 0.0038 +- 0.0003; 2.91 % | 0.0042 +- 0.0004; 2.95 % |
| A8 0.85 ps arms 2.0 % unequal, no trim | 0.012 +- 0.0007; 4.99 % | 0.0084 +- 0.0004; 4.30 % | 0.0086 +- 0.0005; 4.29 % |
| A8 0.40 ps arms 2.0 % unequal, no trim | 0.021 +- 0.001; 6.81 % | 0.014 +- 0.0009; 5.53 % | 0.013 +- 0.0007; 5.46 % |
| A8 0.85 ps budget middle, no trim | 0.0068 +- 0.0004; 3.84 % | 0.005 +- 0.0004; 3.22 % | 0.0054 +- 0.0006; 3.13 % |
| A8 0.85 ps budget middle, trimmed | 0.0048 +- 0.0003; 3.23 % | 0.0038 +- 0.0004; 2.89 % | 0.004 +- 0.0004; 2.89 % |
| A8 0.40 ps budget loose, no trim | 0.022 +- 0.0008; 6.99 % | 0.015 +- 0.0008; 5.64 % | 0.014 +- 0.0007; 5.64 % |
| A8 0.85 ps code first, set U | 0.0042 +- 0.0002; 2.92 % | 0.0031 +- 0.0003; 2.50 % | 0.0034 +- 0.0003; 2.66 % |
| A8 0.40 ps code second, set U | 0.0053 +- 0.0002; 3.29 % | 0.0042 +- 0.0004; 2.93 % | 0.0042 +- 0.0003; 3.06 % |
