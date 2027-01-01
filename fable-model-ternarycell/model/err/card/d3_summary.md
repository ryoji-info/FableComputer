# D3 (d): training with the errors switched on from the first step (A8 noise of 10 dB, nominal scale), against controls

Made by g_d3sum.py at 2026-12-27 19:39:53 from `card\d3all.jsonl`. **Label: a small ternary network (one program)**: networks of 4 blocks of width 256 (the first sitting's size) trained on the card on the series' own papers, 3,300 steps, the first sitting's recipe; not the 27-billion-parameter model of the request. Loss in nats per byte on all 475 held-out windows (121,600 positions); 20 draws of the errors, the same seeds for every network; difference = noisy-trained minus control, draw by draw, +- its standard error (sd over the draws / root 20). 'last' = the state after 3,300 steps, 'best' = the state with the lowest clean selection loss.

## t4c1_best (control) against t4a1_best (trained with A8 at 10 dB from the first step)

| test | control | trained with noise | difference | what the error costs the control |
|---|---|---|---|---|
| none | 2.0538 | 2.0989 | +0.0451 +- 0.0000 | +0.0000 |
| A8 hot arms, kinetic noise, 0.85 ps (0.0278 steps) | 2.0558 | 2.0997 | +0.0440 +- 0.0002 | +0.0020 |
| A8 hot arms, kinetic noise, 0.40 ps (0.0413 steps) | 2.0588 | 2.1012 | +0.0424 +- 0.0002 | +0.0050 |
| A8 10 dB | 2.0776 | 2.1098 | +0.0321 +- 0.0004 | +0.0238 |
| A8 5 dB | 2.1899 | 2.1672 | -0.0227 +- 0.0006 | +0.1361 |
| D16 p=1e-2 | 2.0564 | 2.1000 | +0.0436 +- 0.0001 | +0.0026 |

## t4c1_last (control) against t4a1_last (trained with A8 at 10 dB from the first step)

| test | control | trained with noise | difference | what the error costs the control |
|---|---|---|---|---|
| none | 2.0639 | 2.1011 | +0.0372 +- 0.0000 | +0.0000 |
| A8 hot arms, kinetic noise, 0.85 ps (0.0278 steps) | 2.0654 | 2.1018 | +0.0364 +- 0.0002 | +0.0014 |
| A8 hot arms, kinetic noise, 0.40 ps (0.0413 steps) | 2.0680 | 2.1035 | +0.0355 +- 0.0003 | +0.0040 |
| A8 10 dB | 2.0859 | 2.1119 | +0.0259 +- 0.0005 | +0.0220 |
| A8 5 dB | 2.2131 | 2.1712 | -0.0419 +- 0.0005 | +0.1492 |
| D16 p=1e-2 | 2.0660 | 2.1022 | +0.0362 +- 0.0002 | +0.0020 |

## t4c2_last (control) against t4a2_last (trained with A8 at 10 dB from the first step)

| test | control | trained with noise | difference | what the error costs the control |
|---|---|---|---|---|
| none | 2.0706 | 2.0956 | +0.0251 +- 0.0000 | +0.0000 |
| A8 hot arms, kinetic noise, 0.85 ps (0.0278 steps) | 2.0724 | 2.0962 | +0.0239 +- 0.0002 | +0.0018 |
| A8 hot arms, kinetic noise, 0.40 ps (0.0413 steps) | 2.0752 | 2.0975 | +0.0222 +- 0.0002 | +0.0047 |
| A8 10 dB | 2.0914 | 2.1047 | +0.0133 +- 0.0004 | +0.0208 |
| A8 5 dB | 2.2143 | 2.1606 | -0.0537 +- 0.0006 | +0.1438 |
| D16 p=1e-2 | 2.0725 | 2.0965 | +0.0240 +- 0.0001 | +0.0019 |

