# Remote pulse drivers, design counts, retuning share

## A. Drivers outside the qubit region, cells under their electrodes (pulse line 2.35 to 4.42 pF, 10 us rounds)

| node (fF) | s (dec/V) | k | swing (V) | bound (mW) | coldest stage |
|---|---|---|---|---|---|
| 1000 | 3.87 | 0.5 | 1.34 | 268 to 482 | 4.2 K / 4.2 K |
| 1000 | 3.87 | 0.9 | 0.746 | 77.6 to 144 | 4.2 K / 4.2 K |
| 1000 | 3.87 | 1 | 0.672 | 60.6 to 114 | 4.2 K / 4.2 K |
| 1000 | 10 | 0.5 | 0.52 | 40.1 to 72.1 | 4.2 K / 4.2 K |
| 1000 | 10 | 0.9 | 0.289 | 11.6 to 21.5 | 1.2 K / 1.2 K |
| 1000 | 10 | 1 | 0.26 | 9.07 to 17.1 | 1.2 K / 1.2 K |
| 1000 | 16.6 | 0.5 | 0.313 | 14.6 to 26.2 | 1.2 K / 1.2 K |
| 1000 | 16.6 | 0.9 | 0.174 | 4.22 to 7.8 | 1.2 K / 1.2 K |
| 1000 | 16.6 | 1 | 0.157 | 3.29 to 6.19 | 1.2 K / 1.2 K |
| 1000 | 33.69 | 0.5 | 0.154 | 3.54 to 6.35 | 1.2 K / 1.2 K |
| 1000 | 33.69 | 0.9 | 0.0857 | 1.02 to 1.89 | 1.2 K / 1.2 K |
| 1000 | 33.69 | 1 | 0.0772 | 0.799 to 1.5 | 1.2 K / 1.2 K |
| 70 | 3.87 | 0.5 | 1.34 | 244 to 458 | 4.2 K / 4.2 K |
| 70 | 3.87 | 0.9 | 0.746 | 75 to 141 | 4.2 K / 4.2 K |
| 70 | 3.87 | 1 | 0.672 | 60.6 to 114 | 4.2 K / 4.2 K |
| 70 | 10 | 0.5 | 0.52 | 36.6 to 68.5 | 1.2 K / 4.2 K |
| 70 | 10 | 0.9 | 0.289 | 11.2 to 21.1 | 1.2 K / 1.2 K |
| 70 | 10 | 1 | 0.26 | 9.07 to 17.1 | 1.2 K / 1.2 K |
| 70 | 16.6 | 0.5 | 0.313 | 13.3 to 24.9 | 1.2 K / 1.2 K |
| 70 | 16.6 | 0.9 | 0.174 | 4.07 to 7.66 | 1.2 K / 1.2 K |
| 70 | 16.6 | 1 | 0.157 | 3.29 to 6.19 | 1.2 K / 1.2 K |
| 70 | 33.69 | 0.5 | 0.154 | 3.22 to 6.04 | 1.2 K / 1.2 K |
| 70 | 33.69 | 0.9 | 0.0857 | 0.989 to 1.86 | 1.2 K / 1.2 K |
| 70 | 33.69 | 1 | 0.0772 | 0.799 to 1.5 | 1.2 K / 1.2 K |

## B. Designs of Figs 4c and 5b

Grid 900 designs, per architecture {'NSW': 90, 'TG': 90, 'TGD': 90, 'BOOT': 90, 'TSW': 90, 'TGH': 90, 'TSWB': 90, 'NTB': 90, 'TSWO': 90, 'BOOTT': 90}.
Finite power at 99.9 % and 10 dec/V: 710 ({'NSW': 75, 'TG': 66, 'TGD': 75, 'BOOT': 78, 'TSW': 66, 'TGH': 66, 'TSWB': 66, 'NTB': 74, 'TSWO': 66, 'BOOTT': 78}).
Plotted (six architectures, finite power): 426; Fig. 5b plots the same set: True.
Front over all finite designs: NSW 19.2 um2 2.83e-11 W, BOOT 31.0 um2 2.83e-11 W, NSW 76.7 um2 9.86e-12 W, NSW 476.7 um2 1.96e-12 W, NSW 1476.7 um2 6.54e-13 W, NSW 7476.7 um2 1.33e-13 W.
Front over the plotted designs: NSW 19.2 um2 2.83e-11 W, NSW 76.7 um2 9.86e-12 W, NSW 476.7 um2 1.96e-12 W, NSW 1476.7 um2 6.54e-13 W, NSW 7476.7 um2 1.33e-13 W.

## C. Share of time spent retuning (1.7 s to 2.9 h per full retune)

| interval | share |
|---|---|
| daily | 2e-05 to 0.12 |
| every 6 h | 7.9e-05 to 0.48 |
| every 3 h | 0.00016 to 0.97 |
| every 2 h | 0.00024 to 1.4 |
