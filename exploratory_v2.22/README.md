# Exploratory analyses for manuscript draft v2.22 (28 Nov 2026)

Asked for by AI checks of draft v2.21. All of them were chosen after every pre-specified result was known, so they are **exploratory**
(the set-C analyses are post hoc: Table 7 was already known). No earlier result file was changed.

| Script | What it does | Manuscript | Output |
|---|---|---|---|
| `shortlist_failures.py` | Two-option shortlists among the six label-free options on set C: the two smallest check penalties, the two smallest shares of changed records, and the fixed pair map + pseudo-label retraining; the two failures of H3 (Q4_K_M, high load) paired by episode under the old and the gold records (10,000 bootstrap resamples, seed 7). Reads only the saved outputs of the single frozen run. | V-M.8, Table 7 (last column), Table S7 | `out/shortlist_failures.json`, `.md` |
| `fw_records.py C` / `fw_records.py AB` | Rebuilds the records of all 39 candidates per target by executing, unchanged, the fitting block of the frozen `check_confirmation/check_confirm.py` (same code, same seeds) and measures, against the old records, the share of reports whose action differs, and whose action agrees but sensor or priority differs; also corrections and new errors against gold. Self-check: the saved flips, sensor flips and accuracy drops are reproduced for all 468 set-C and 234 set-A/B candidate-condition rows. | V-M.8 | `out/fw_records_C.json`, `out/fw_records_AB.json`, logs |
| `fw_analysis.py` | Field-weighted disagreement score: non-negative least-squares weights per load, fitted on the 39 candidates of sets A and B (true penalties of the earlier run R11), frozen, applied to set C; Spearman correlation with the true penalty, pick and top-two shortlist, against the check and the flips. | V-M.8, Table 7 (field-weighted column), Table S7 | `out/fw_analysis.json`, `.md` |
| `fw_upper_bound.py` | The same score with weights refitted on each set-C condition itself (optimistic). | V-M.8 | `out/fw_upper_bound.json` |
| `cpu_replay.py` | Replays the 20 episodes of CPU deployment run A (400 style-B development reports, medium load) with the FP16 classifier unchanged, the label-free map and 1,000-label retraining, on the CPU vectors saved by the run and on the saved GPU vectors; paired episode bootstrap (10,000, seed 7). Self-checks: the refitted folded map equals `deployment_check/folded/folded_q4.npz`; the map's CPU records equal the 400 live records; the map's replays give the run's 65 (GPU) and 66 (CPU) missed incidents. | V-M.6, Table S8 | `out/cpu_replay.json`, `.md` |

Paths are set in `paths_v222.py` (environment variables `EDGESAR_REPO`, `EDGESAR_ROOT_DIR`, `EDGESAR_FRESH_CASES`, `EDGESAR_FRESH_VECTORS`,
`EDGESAR_VECTORS_C`, `EDGESAR_CPU_VECTORS`). The hidden vectors are not redistributed (Llama 3.2 Community License); re-create them with the
extraction scripts of `fresh_confirmation/`, `check_confirmation/` (`extract_c.py`) and `deployment_check/` (`deploy_bench.py`, which saves
`live_vectors_q4_prefix.npy`). Order: `fw_records.py AB`, `fw_records.py C`, then the others. The second full run of every script gave
byte-identical outputs.
