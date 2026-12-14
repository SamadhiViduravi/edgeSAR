# Human-written pilot: results (INTERIM: card-intended labels, not the independent labels)

> **VOID CPU ROWS (deviation D6, 14 Dec 2026):** the CPU settings of this run used the GPU for the prompt work (vectors bit-for-bit identical to the GPU ones). Every CPU line below (records, CPU vs GPU change, CPU missions) is void. A CPU-only re-run replaces them.
>
> **Post hoc note (D7):** most action messages became NO_ACTION for every reader because the frozen landmark matcher is case-sensitive; see results_posthoc_exploratory.md.


110 messages from 12 writers. Readers frozen (fitted on synthetic development reports only).

## Laptop reproduces the paper's GPU vectors (reference reports)

- f16_gpu: minimum cosine 1.000000, mean 1.000000
- q4_gpu: minimum cosine 1.000000, mean 1.000000
- q4_cpu: minimum cosine 1.000000, mean 1.000000
- f16_cpu: minimum cosine 1.000000, mean 1.000000

## Records (GPU)

| Reader | Whole record | Action |
|---|---:|---:|
| f16p | 42.7% | 46.4% |
| rawp | 42.7% | 46.4% |
| recp | 41.8% | 46.4% |
| alnp | 42.7% | 46.4% |
| q4p | 42.7% | 46.4% |
| tfidf | 41.8% | 45.5% |
| rule | 42.7% | 44.5% |

## Records (CPU)

| Reader | Whole record | Action |
|---|---:|---:|
| f16p | 42.7% | 46.4% |
| rawp | 42.7% | 46.4% |
| recp | 41.8% | 46.4% |
| alnp | 42.7% | 46.4% |
| q4p | 42.7% | 46.4% |
| tfidf | 41.8% | 45.5% |
| rule | 42.7% | 44.5% |

## CPU vs GPU: share of records that change

- f16p: 0.0%
- rawp: 0.0%
- recp: 0.0%
- alnp: 0.0%
- q4p: 0.0%

## Missions (GPU; exploratory, episodes pooled over 3 arrival seeds)

| Load | Reader | Missed | Missed % | vs FP16 (pp, 95% range) |
|---|---|---:|---:|---|
| L | gold | 6 of 511 | 1.17 |  |
| L | f16p | 89 of 511 | 17.42 |  |
| L | rawp | 90 of 511 | 17.61 | +0.20 (+0.00 to +0.61) |
| L | recp | 89 of 511 | 17.42 | +0.00 (+0.00 to +0.00) |
| L | alnp | 91 of 511 | 17.81 | +0.39 (+0.00 to +0.99) |
| L | q4p | 91 of 511 | 17.81 | +0.39 (+0.00 to +0.99) |
| L | tfidf | 85 of 511 | 16.63 | -0.78 (-1.45 to -0.19) |
| L | rule | 89 of 511 | 17.42 | +0.00 (-0.58 to +0.59) |
| M | gold | 20 of 511 | 3.91 |  |
| M | f16p | 100 of 511 | 19.57 |  |
| M | rawp | 103 of 511 | 20.16 | +0.59 (-0.78 to +1.95) |
| M | recp | 101 of 511 | 19.77 | +0.20 (-0.77 to +1.23) |
| M | alnp | 103 of 511 | 20.16 | +0.59 (-0.40 to +1.82) |
| M | q4p | 103 of 511 | 20.16 | +0.59 (-0.40 to +1.82) |
| M | tfidf | 102 of 511 | 19.96 | +0.39 (-0.81 to +1.78) |
| M | rule | 98 of 511 | 19.18 | -0.39 (-1.70 to +0.98) |
| H | gold | 74 of 511 | 14.48 |  |
| H | f16p | 138 of 511 | 27.01 |  |
| H | rawp | 141 of 511 | 27.59 | +0.59 (-0.99 to +2.22) |
| H | recp | 144 of 511 | 28.18 | +1.17 (-0.20 to +2.78) |
| H | alnp | 139 of 511 | 27.20 | +0.20 (+0.00 to +0.61) |
| H | q4p | 139 of 511 | 27.20 | +0.20 (+0.00 to +0.61) |
| H | tfidf | 139 of 511 | 27.20 | +0.20 (-1.15 to +1.60) |
| H | rule | 145 of 511 | 28.38 | +1.37 (+0.00 to +2.92) |

## Missions (CPU; exploratory, episodes pooled over 3 arrival seeds)

| Load | Reader | Missed | Missed % | vs FP16 (pp, 95% range) |
|---|---|---:|---:|---|
| L | gold | 6 of 511 | 1.17 |  |
| L | f16p | 89 of 511 | 17.42 |  |
| L | rawp | 90 of 511 | 17.61 | +0.20 (+0.00 to +0.61) |
| L | recp | 89 of 511 | 17.42 | +0.00 (+0.00 to +0.00) |
| L | alnp | 91 of 511 | 17.81 | +0.39 (+0.00 to +0.99) |
| L | q4p | 91 of 511 | 17.81 | +0.39 (+0.00 to +0.99) |
| L | tfidf | 85 of 511 | 16.63 | -0.78 (-1.45 to -0.19) |
| L | rule | 89 of 511 | 17.42 | +0.00 (-0.58 to +0.59) |
| M | gold | 20 of 511 | 3.91 |  |
| M | f16p | 100 of 511 | 19.57 |  |
| M | rawp | 103 of 511 | 20.16 | +0.59 (-0.78 to +1.95) |
| M | recp | 101 of 511 | 19.77 | +0.20 (-0.77 to +1.23) |
| M | alnp | 103 of 511 | 20.16 | +0.59 (-0.40 to +1.82) |
| M | q4p | 103 of 511 | 20.16 | +0.59 (-0.40 to +1.82) |
| M | tfidf | 102 of 511 | 19.96 | +0.39 (-0.81 to +1.78) |
| M | rule | 98 of 511 | 19.18 | -0.39 (-1.70 to +0.98) |
| H | gold | 74 of 511 | 14.48 |  |
| H | f16p | 138 of 511 | 27.01 |  |
| H | rawp | 141 of 511 | 27.59 | +0.59 (-0.99 to +2.22) |
| H | recp | 144 of 511 | 28.18 | +1.17 (-0.20 to +2.78) |
| H | alnp | 139 of 511 | 27.20 | +0.20 (+0.00 to +0.61) |
| H | q4p | 139 of 511 | 27.20 | +0.20 (+0.00 to +0.61) |
| H | tfidf | 139 of 511 | 27.20 | +0.20 (-1.15 to +1.60) |
| H | rule | 145 of 511 | 28.38 | +1.37 (+0.00 to +2.92) |
