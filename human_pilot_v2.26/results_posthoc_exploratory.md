# Human-written pilot: POST HOC exploratory checks (not in the hashed plan)

Intended (card) labels, GPU vectors, 110 messages from 12 writers. Written after the frozen analysis was seen.

## 1. Action head alone (before the landmark/incident string matcher)

| Reader | Action head = intended | Same action as FP16 head |
|---|---:|---:|
| f16p | 72.7% | 100.0% |
| rawp | 68.2% | 79.1% |
| recp | 72.7% | 93.6% |
| alnp | 70.0% | 90.0% |
| q4p | 69.1% | 86.4% |

## 2. Landmark matcher: exact case (frozen pipeline) vs ignore case (post hoc)

| Reader | Whole record, exact | Whole record, ignore case | Action, exact | Action, ignore case |
|---|---:|---:|---:|---:|
| f16p | 42.7% | 57.3% | 46.4% | 72.7% |
| rawp | 42.7% | 55.5% | 46.4% | 73.6% |
| recp | 41.8% | 57.3% | 46.4% | 73.6% |
| alnp | 42.7% | 59.1% | 46.4% | 72.7% |
| q4p | 42.7% | 57.3% | 46.4% | 70.9% |
| tfidf | 41.8% | 47.3% | 45.5% | 73.6% |
| rule | 42.7% | 55.5% | 44.5% | 62.7% |

### Missions, load L (missed % of real incidents; difference vs FP16 reader, pp, 95% range)

| Reader | Exact case | Ignore case |
|---|---|---|
| gold | 1.17% | 1.17% |
| f16p | 17.42% | 12.52% |
| rawp | 17.61% (+0.20; +0.00 to +0.61) | 17.03% (+4.50; +3.20 to +5.75) |
| recp | 17.42% (+0.00; +0.00 to +0.00) | 10.96% (-1.57; -2.79 to -0.39) |
| alnp | 17.81% (+0.39; +0.00 to +0.99) | 11.74% (-0.78; -1.79 to +0.20) |
| q4p | 17.81% (+0.39; +0.00 to +0.99) | 11.74% (-0.78; -2.07 to +0.41) |
| tfidf | 16.63% (-0.78; -1.45 to -0.19) | 8.41% (-4.11; -6.31 to -2.04) |
| rule | 17.42% (+0.00; -0.58 to +0.59) | 13.11% (+0.59; -1.40 to +2.50) |

### Missions, load M (missed % of real incidents; difference vs FP16 reader, pp, 95% range)

| Reader | Exact case | Ignore case |
|---|---|---|
| gold | 3.91% | 3.91% |
| f16p | 19.57% | 14.09% |
| rawp | 20.16% (+0.59; -0.78 to +1.95) | 19.37% (+5.28; +3.19 to +7.55) |
| recp | 19.77% (+0.20; -0.77 to +1.23) | 14.68% (+0.59; -1.42 to +2.99) |
| alnp | 20.16% (+0.59; -0.40 to +1.82) | 14.48% (+0.39; -1.81 to +3.04) |
| q4p | 20.16% (+0.59; -0.40 to +1.82) | 14.29% (+0.20; -1.62 to +1.98) |
| tfidf | 19.96% (+0.39; -0.81 to +1.78) | 13.11% (-0.98; -3.86 to +1.69) |
| rule | 19.18% (-0.39; -1.70 to +0.98) | 15.07% (+0.98; -1.59 to +3.70) |

### Missions, load H (missed % of real incidents; difference vs FP16 reader, pp, 95% range)

| Reader | Exact case | Ignore case |
|---|---|---|
| gold | 14.48% | 14.48% |
| f16p | 27.01% | 24.27% |
| rawp | 27.59% (+0.59; -0.99 to +2.22) | 27.01% (+2.74; +0.00 to +5.76) |
| recp | 28.18% (+1.17; -0.20 to +2.78) | 24.27% (+0.00; -3.31 to +3.03) |
| alnp | 27.20% (+0.20; +0.00 to +0.61) | 25.44% (+1.17; -1.20 to +3.56) |
| q4p | 27.20% (+0.20; +0.00 to +0.61) | 25.64% (+1.37; -0.57 to +3.45) |
| tfidf | 27.20% (+0.20; -1.15 to +1.60) | 22.11% (-2.15; -6.78 to +2.36) |
| rule | 28.38% (+1.37; +0.00 to +2.92) | 26.61% (+2.35; -2.59 to +7.16) |
