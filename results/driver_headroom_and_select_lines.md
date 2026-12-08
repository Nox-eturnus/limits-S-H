# Driver headroom at 140 mK, select-line limits, charge-locked cell, device noise

## A. Select-line coupling limits (C_c = b C_node / 2.1 V)

| Point | printed 1 pF / 70 fF | operational 1 pF / 70 fF | equal signs 1 pF / 70 fF | ratio |
|---|---|---|---|---|
| 33.69|0.0001 | 0.06 fF / 4.2 aF | 0.061 fF / 4.3 aF | 0.053 fF / 3.7 aF | 1.16 |
| 33.69|0.001 | 0.19 fF / 13.0 aF | 0.192 fF / 13.5 aF | 0.166 fF / 11.6 aF | 1.16 |
| 10|0.001 | 0.65 fF / 45.0 aF | 0.648 fF / 45.4 aF | 0.380 fF / 26.6 aF | 1.70 |

## B. Static power left per driver where Table S27 gives 140 mK

| node pF / s / target / k / round | pulse (uW) | static max (uW) | left per driver, max static (pW) | range over designs (pW) |
|---|---|---|---|---|
| 1000|16.6|0.001|k0.9|10us | 155.8 | 1.57 | 75 | 75 to 75 |
| 1000|16.6|0.0001|k0.9|10us | 155.8 | 4.60 | 69 | 69 to 71 |
| 1000|33.69|0.001|k0.9|10us | 37.8 | 2.85 | 279 | 279 to 279 |
| 1000|33.69|0.0001|k0.9|10us | 37.8 | 10.54 | 265 | 265 to 273 |
| 70|10|0.001|k0.9|10us | 30.0 | 7.68 | 284 | 284 to 288 |
| 70|10|0.0001|k0.9|10us | 30.0 | 20.38 | 262 | 262 to 270 |
| 70|16.6|0.001|k0.5|10us | 98.1 | 21.11 | 141 | 141 to 163 |
| 70|16.6|0.001|k0.9|1us | 109.0 | 21.11 | 122 | 122 to 144 |
| 70|16.6|0.001|k0.9|10us | 10.9 | 21.11 | 294 | 294 to 315 |
| 70|16.6|0.0001|k0.5|10us | 98.1 | 29.67 | 126 | 126 to 127 |
| 70|16.6|0.0001|k0.9|1us | 109.0 | 29.67 | 107 | 107 to 108 |
| 70|16.6|0.0001|k0.9|10us | 10.9 | 29.67 | 279 | 279 to 280 |
| 70|33.69|0.001|k0.5|10us | 23.8 | 22.03 | 270 | 270 to 278 |
| 70|33.69|0.001|k0.9|1us | 26.5 | 22.03 | 265 | 265 to 274 |
| 70|33.69|0.001|k0.9|10us | 2.6 | 22.03 | 307 | 307 to 315 |
| 70|33.69|0.0001|k0.5|10us | 23.8 | 171.74 | 8 | 8 to 51 |
| 70|33.69|0.0001|k0.9|1us | 26.5 | 171.74 | 3 | 3 to 46 |
| 70|33.69|0.0001|k0.9|10us | 2.6 | 171.74 | 45 | 45 to 88 |

## C. Designs without a droop budget (static load None)

- 70|10|0.0001: bootstrapped (transistor level), 0.3 V underdrive
- 70|16.6|0.0001: bootstrapped (transistor level), 0.3 V underdrive
- 70|33.69|0.001: bootstrapped (transistor level), 0.3 V underdrive
- 70|33.69|0.0001: bootstrapped (transistor level), 0.3 V underdrive

## D. Charge-locked TG (2 pF node) against the TG (1 pF) of Table S3

- ratios: {"per_channel": 1.89, "shared": 1.88, "hold_designed": 1.83, "hold_mitigated": 2.0}
- TG scaled to 2 pF by 1/C: {"per_channel": "2.2", "shared": "1.83", "hold_designed_s": "1.86e-05", "hold_mitigated_s": "0.0076"}
- pedestal ratio TG / CLK, Fig. 3a data: [1.85, 1.86, 1.86, 1.87, 1.87, 1.87, 1.86]

## E. Share of the 99.99 % target used by device 1/f noise at 33.69 dec/V

| retuning interval | 1/f budget (uV/sqrt Hz) | share, 9 uV | share, 49 uV |
|---|---|---|---|
| 100 s | 36.8 | 0.062 | 1.77 |
| 1 h | 34.0 | 0.072 | 2.07 |
| 3 h | 33.3 | 0.075 | 2.17 |
| 6 h | 32.9 | 0.077 | 2.22 |
| 1 day | 32.0 | 0.081 | 2.34 |
