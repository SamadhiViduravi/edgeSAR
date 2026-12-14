# Exploratory pilot on human-written messages (manuscript v2.26, Section V-N; supplementary Section S-E)

Adult volunteers read made-up flood situation cards on a study web page and typed short messages to a control room.
This folder holds the code, the dated deviations and SHA-256 hashes, and the aggregate results of the interim analysis of 14 Dec 2026
(110 messages from 12 writers). **Everything here is exploratory.** The reference record of each message is the record its card asked the
writer to convey, not an independent human label.

**Not in this folder:** the messages themselves, the cards with their answer key, the hidden vectors and anything that names a writer.
The messages will be released without nicknames, as the writers were told, after the revised ethics declaration is accepted.
The scripts therefore cannot be rerun from this folder alone.

| File | What it is |
|---|---|
| `DEVIATIONS_and_HASHES.md` | Deviations D1 to D9 from the frozen protocol (1 Dec 2026), with dates, and the hashes taken before extraction |
| `make_cases.py` | Builds the cases from the study export and applies the pre-set exclusions |
| `get_human_vectors.py` | Reads the hidden vectors on the laptop (FP16 and Q4 on the GPU; its CPU settings were not CPU-only, see D6) |
| `get_cpu_vectors.py` | CPU-only re-run (CPU-only llama.cpp copy, GPU hidden, nvidia-smi check) |
| `analyze.py` | The frozen analysis (hashed before extraction) |
| `explore_posthoc.py`, `explore_posthoc_v2.py` | Post hoc exploratory checks (action head alone; matcher that ignores case; GPU and CPU) |
| `make_label_sheets.py` | Makes the two labelling sheets (the independent labelling was not done; see D8) |
| `results_human_pilot.md/.json` | Frozen analysis, GPU and CPU-only vectors |
| `results_human_pilot_RUN1_cpu_void.*` | First run; its CPU rows are void (D6) |
| `results_posthoc_exploratory.md`, `results_posthoc_v2.md/.json` | Post hoc checks; v2 gives Table 9 of the paper and Tables S11 to S15 |
