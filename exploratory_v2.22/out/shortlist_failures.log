# Shortlists of two label-free options on set C (post hoc, exploratory; v2.22)

Source: the saved outputs of the single frozen run (`results/check_results.json`). Excess = true penalty of the better kept option minus that of the best of the six (pp).

| Condition | Best option | Check: kept | Excess | Flips: kept | Excess | Fixed pair (map, pseudo-labels): excess |
|---|---|---|---:|---|---:|---:|
| Q4_K_M C1 L | Procrustes | map + pseudo-labels | 0.05 | map + pseudo-labels | 0.05 | 0.05 |
| Q4_K_M C1 M | pseudo-labels | pseudo-labels + map | 0.00 | map + pseudo-labels | 0.00 | 0.00 |
| Q4_K_M C1 H | pseudo-labels | map + pseudo-labels | 0.00 | map + pseudo-labels | 0.00 | 0.00 |
| Q4_K_M C2 L | pseudo-labels | pseudo-labels + Procrustes | 0.00 | map + Procrustes | 0.03 | 0.00 |
| Q4_K_M C2 M | pseudo-labels | map + pseudo-labels | 0.00 | map + Procrustes | 0.18 | 0.00 |
| Q4_K_M C2 H | pseudo-labels | map + pseudo-labels | 0.00 | map + Procrustes | 0.47 | 0.00 |
| Q3_K_M C1 L | map | map + pseudo-labels | 0.00 | map + pseudo-labels | 0.00 | 0.00 |
| Q3_K_M C1 M | map | pseudo-labels + map | 0.00 | map + pseudo-labels | 0.00 | 0.00 |
| Q3_K_M C1 H | map | map + pseudo-labels | 0.00 | map + pseudo-labels | 0.00 | 0.00 |
| Q3_K_M C2 L | map | map + pseudo-labels | 0.00 | map + pseudo-labels | 0.00 | 0.00 |
| Q3_K_M C2 M | map | map + pseudo-labels | 0.00 | map + pseudo-labels | 0.00 | 0.00 |
| Q3_K_M C2 H | map | map + pseudo-labels | 0.00 | map + pseudo-labels | 0.00 | 0.00 |

| Shortlist | Contains the best (of 12) | Largest excess (pp) | Mean excess (pp) |
|---|---:|---:|---:|
| check, top one (the H3 pick) | 7 | 0.94 | 0.141 |
| check, top two | 11 | 0.05 | 0.004 |
| check, top three | 12 | 0.00 | 0.000 |
| flips, top two | 8 | 0.47 | 0.061 |
| fixed pair: map and pseudo-labels | 11 | 0.05 | 0.004 |

The check's top two were the fixed pair in 11 of 12 conditions.

## The two H3 failures (Q4_K_M, high load): map minus pseudo-label retraining, paired by episode

| Set | Under old records (check), pp (95% CI) | Under gold records (true), pp (95% CI) | True penalty of the map | of pseudo-labels | Episodes |
|---|---|---|---:|---:|---:|
| C1 | -0.15 (-0.58 to +0.28) | +0.33 (-0.17 to +0.84) | +0.17 | -0.17 | 150 |
| C2 | -0.03 (-0.76 to +0.69) | +0.94 (+0.16 to +1.78) | +0.55 | -0.39 | 100 |
