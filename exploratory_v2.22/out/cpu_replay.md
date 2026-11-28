# CPU replay: unchanged FP16 heads against the label-free map on the laptop-CPU Q4 vectors (exploratory, v2.22)

400 style-B development reports, the 20 episodes of deployment run A (medium load), 752 incidents.

| Arm | Missed on GPU vectors (%) | Missed on CPU vectors (%) | Records changed GPU to CPU (of 400) | Record accuracy GPU / CPU (%) |
|---|---:|---:|---:|---:|
| unchanged | 14.89 (112) | 14.36 (108) | 35 | 60.0 / 61.2 |
| map | 8.64 (65) | 8.78 (66) | 42 | 71.2 / 68.2 |
| retrained | 8.64 (65) | 8.51 (64) | 48 | 72.8 / 72.0 |
| FP16 classifier on FP16 vectors | 8.11 (61) | | | 71.8 |
| gold records | 6.38 (48) | | | |

| Paired difference (20 episodes) | pp (95% CI) |
|---|---|
| unchanged minus map, CPU | +5.59 (+3.75 to +7.57) |
| unchanged minus map, GPU | +6.25 (+4.16 to +8.51) |
| unchanged minus FP16, CPU | +6.25 (+4.41 to +8.16) |
| map minus FP16, CPU | +0.66 (-0.62 to +2.13) |
| map minus retrained, CPU | +0.27 (-0.27 to +0.95) |
| map minus retrained, GPU | +0.00 (-0.69 to +0.65) |
| unchanged CPU minus unchanged GPU | -0.53 (-1.27 to +0.13) |
| map CPU minus map GPU | +0.13 (-0.52 to +0.91) |
