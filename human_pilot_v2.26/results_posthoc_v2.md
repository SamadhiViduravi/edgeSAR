# Human-written pilot, POST HOC exploratory checks v2 (GPU and CPU-only vectors)

Intended (card) labels; 110 messages from 12 writers. Written after the frozen results were seen (deviations D6, D7).

## Action head alone (before the landmark/incident string matcher)

| Reader | GPU: = intended | vs FP16 head, pp (95% CI, bootstrap over messages) | same action as FP16 head | CPU: = intended | changed CPU vs GPU |
|---|---:|---|---:|---:|---:|
| f16p | 72.7% |  |  | 72.7% | 0.0% |
| rawp | 68.2% | -4.5 (-10.9 to +2.7) | 79.1% | 66.4% | 4.5% |
| recp | 72.7% | +0.0 (-3.6 to +3.6) | 93.6% | 70.0% | 8.2% |
| alnp | 70.0% | -2.7 (-8.2 to +2.7) | 90.0% | 67.3% | 5.5% |
| q4p | 69.1% | -3.6 (-10.0 to +2.7) | 86.4% | 68.2% | 7.3% |

## Matcher: exact_case (frozen pipeline)

| Reader | Whole record GPU | Action GPU | Whole record CPU | Records changed CPU vs GPU |
|---|---:|---:|---:|---:|
| f16p | 42.7% | 46.4% | 42.7% | 0.9% |
| rawp | 42.7% | 46.4% | 43.6% | 1.8% |
| recp | 41.8% | 46.4% | 41.8% | 2.7% |
| alnp | 42.7% | 46.4% | 42.7% | 0.9% |
| q4p | 42.7% | 46.4% | 42.7% | 2.7% |
| tfidf | 41.8% | 45.5% | 41.8% |  |
| rule | 42.7% | 44.5% | 42.7% |  |

Missions, GPU vectors (missed % of real incidents; vs FP16 reader in pp, episode bootstrap; episodes reuse the same messages, so the ranges are too narrow)

| Reader | L | M | H |
|---|---|---|---|
| gold | 1.17% | 3.91% | 14.48% |
| f16p | 17.42% | 19.57% | 27.01% |
| rawp | 17.61% (+0.20; +0.00 to +0.61) | 20.16% (+0.59; -0.78 to +1.95) | 27.59% (+0.59; -0.99 to +2.22) |
| recp | 17.42% (+0.00; +0.00 to +0.00) | 19.77% (+0.20; -0.77 to +1.23) | 28.18% (+1.17; -0.20 to +2.78) |
| alnp | 17.81% (+0.39; +0.00 to +0.99) | 20.16% (+0.59; -0.40 to +1.82) | 27.20% (+0.20; +0.00 to +0.61) |
| q4p | 17.81% (+0.39; +0.00 to +0.99) | 20.16% (+0.59; -0.40 to +1.82) | 27.20% (+0.20; +0.00 to +0.61) |
| tfidf | 16.63% (-0.78; -1.45 to -0.19) | 19.96% (+0.39; -0.81 to +1.78) | 27.20% (+0.20; -1.15 to +1.60) |
| rule | 17.42% (+0.00; -0.58 to +0.59) | 19.18% (-0.39; -1.70 to +0.98) | 28.38% (+1.37; +0.00 to +2.92) |

Missions, CPU vectors (missed % of real incidents; vs FP16 reader in pp, episode bootstrap; episodes reuse the same messages, so the ranges are too narrow)

| Reader | L | M | H |
|---|---|---|---|
| gold | 1.17% | 3.91% | 14.48% |
| f16p | 17.42% | 19.96% | 27.20% |
| rawp | 17.22% (-0.20; -0.61 to +0.00) | 19.96% (+0.00; -1.77 to +1.72) | 27.98% (+0.78; -0.94 to +2.63) |
| recp | 17.42% (+0.00; -0.59 to +0.59) | 20.16% (+0.20; -1.19 to +1.59) | 28.38% (+1.17; -0.20 to +2.78) |
| alnp | 17.81% (+0.39; +0.00 to +0.99) | 20.16% (+0.20; +0.00 to +0.60) | 27.20% (+0.00; +0.00 to +0.00) |
| q4p | 17.42% (+0.00; -0.59 to +0.59) | 19.57% (-0.39; -1.15 to +0.39) | 27.20% (+0.00; -1.15 to +1.16) |
| tfidf | 16.63% (-0.78; -1.45 to -0.19) | 19.96% (+0.00; -0.80 to +1.01) | 27.20% (+0.00; -1.32 to +1.38) |
| rule | 17.42% (+0.00; -0.58 to +0.59) | 19.18% (-0.78; -2.12 to +0.40) | 28.38% (+1.17; -0.19 to +2.73) |

## Matcher: ignore_case (post hoc)

| Reader | Whole record GPU | Action GPU | Whole record CPU | Records changed CPU vs GPU |
|---|---:|---:|---:|---:|
| f16p | 57.3% | 72.7% | 58.2% | 1.8% |
| rawp | 55.5% | 73.6% | 54.5% | 8.2% |
| recp | 57.3% | 73.6% | 54.5% | 18.2% |
| alnp | 59.1% | 72.7% | 57.3% | 10.9% |
| q4p | 57.3% | 70.9% | 55.5% | 10.0% |
| tfidf | 47.3% | 73.6% | 47.3% |  |
| rule | 55.5% | 62.7% | 55.5% |  |

Missions, GPU vectors (missed % of real incidents; vs FP16 reader in pp, episode bootstrap; episodes reuse the same messages, so the ranges are too narrow)

| Reader | L | M | H |
|---|---|---|---|
| gold | 1.17% | 3.91% | 14.48% |
| f16p | 12.52% | 14.09% | 24.27% |
| rawp | 17.03% (+4.50; +3.20 to +5.75) | 19.37% (+5.28; +3.19 to +7.55) | 27.01% (+2.74; +0.00 to +5.76) |
| recp | 10.96% (-1.57; -2.79 to -0.39) | 14.68% (+0.59; -1.42 to +2.99) | 24.27% (+0.00; -3.31 to +3.03) |
| alnp | 11.74% (-0.78; -1.79 to +0.20) | 14.48% (+0.39; -1.81 to +3.04) | 25.44% (+1.17; -1.20 to +3.56) |
| q4p | 11.74% (-0.78; -2.07 to +0.41) | 14.29% (+0.20; -1.62 to +1.98) | 25.64% (+1.37; -0.57 to +3.45) |
| tfidf | 8.41% (-4.11; -6.31 to -2.04) | 13.11% (-0.98; -3.86 to +1.69) | 22.11% (-2.15; -6.78 to +2.36) |
| rule | 13.11% (+0.59; -1.40 to +2.50) | 15.07% (+0.98; -1.59 to +3.70) | 26.61% (+2.35; -2.59 to +7.16) |

Missions, CPU vectors (missed % of real incidents; vs FP16 reader in pp, episode bootstrap; episodes reuse the same messages, so the ranges are too narrow)

| Reader | L | M | H |
|---|---|---|---|
| gold | 1.17% | 3.91% | 14.48% |
| f16p | 12.52% | 13.89% | 22.50% |
| rawp | 17.42% (+4.89; +3.75 to +6.00) | 20.74% (+6.85; +4.30 to +9.34) | 27.40% (+4.89; +1.52 to +8.42) |
| recp | 11.94% (-0.59; -2.22 to +1.19) | 15.66% (+1.76; -0.60 to +4.46) | 25.24% (+2.74; +0.59 to +4.74) |
| alnp | 11.74% (-0.78; -1.61 to +0.00) | 13.89% (+0.00; -1.56 to +1.54) | 24.46% (+1.96; +0.39 to +3.60) |
| q4p | 11.55% (-0.98; -2.33 to +0.42) | 14.87% (+0.98; -0.61 to +2.67) | 25.05% (+2.54; +0.72 to +4.40) |
| tfidf | 8.41% (-4.11; -6.45 to -1.81) | 13.11% (-0.78; -3.66 to +1.83) | 22.11% (-0.39; -3.80 to +3.16) |
| rule | 13.11% (+0.59; -1.37 to +2.40) | 15.07% (+1.17; -1.40 to +3.80) | 26.61% (+4.11; +0.00 to +8.26) |
