# Human-written reports: dated deviations from protocol v1 (1 Dec 2026), and the analysis fixed before extraction

The protocol file itself is frozen and is not edited. Its "Deviations" section is continued here.

## Deviations (dated)

**D1 (14 Dec 2026).** The supervisors asked for the final paper by email on 15 Dec (submission planned for 20 Dec). The study page
stays open, but an **interim analysis** is run on the 145 messages saved by 14 Dec 2026, 14:06 (export `data_snapshot_2026-12-14_1406.xlsx`).
If the two independent labellers finish in time, their settled labels are used; otherwise the interim results use the cards' intended
labels and are marked INTERIM everywhere. The final analysis uses all messages after the page closes, with the independent labels.

**D2 (14 Dec 2026).** Writers W001 and W002 are the researcher's own test accounts (planned on 1 Dec to be blocked; the block was not
applied). The researcher knows the generator and the cards, so these 31 messages are left out. Not a content-based exclusion.

**D3 (14 Dec 2026).** The interim run has the frozen readers available in the product engine: FP16 classifier, Q4 unchanged, recentring,
alignment map, all-label Q4 retraining, TF-IDF, keyword rules. The five 100-label retraining draws of protocol section 10 are added in the
final analysis.

**D4 (14 Dec 2026).** The prompt needs a sender word; "Ground team" is used for every message (the cards cast the writer as a helper on foot).
Time and open cases come from the card the message answered.

**D5 (14 Dec 2026).** Added, in answer to the reviewers: the same messages are also read with Q4_K_M (and FP16 if time allows) on the CPU,
to measure how many records change between CPU and GPU.

## Counts at the interim cut (14 Dec 2026, 14:06)

145 saved messages from 14 writers; left out 35 (31 D2, 4 with both big_chunk and fast_typing); **110 messages from 12 writers** analysed.

## Fixed before any hidden vector of a human message was extracted (SHA-256)

| File | SHA-256 |
|---|---|
| make_cases.py | `3cae95e9be855644f41d8b765957156dc6aee6377c5053bbd03badcb67f6d928` |
| get_human_vectors.py | `b085e62f711f3dc98277ef5fb38ce873f8bead11de3e059a6a3bd00bcdcd3f7f` |
| analyze.py | `25be715437cd67bf785080232a6f362ceefcf5d0816850058a568735a1220858` |
| make_label_sheets.py | `93d91b4fb0b210c27ed56f062dd2d33d4b121cc7ad47d4656ffc67f93ea06369` |
| prompts.json | `239d9e729f3bd3265b0fff4974428572ba5f89196a96ec3268be5ed79310db10` |
| cases_human.jsonl | `cb4199c67857920ac0c9c5a85afaa7b5432f7493dd4cb0ca349e0bda92fa2a7d` |

The analysis was tested on made-up vectors only (to check that it runs); no human-message vector existed when these hashes were taken.

## Added after the first run (14 Dec 2026, evening)

**D2, confirmed (14 Dec 2026).** The researcher confirmed that W002 is his own account: he wrote those messages himself
because the invited helpers had not written yet. They stay excluded (he knows the cards and the generator).

**D6 (14 Dec 2026). The first "CPU" vectors are not a CPU test.** In `human_vectors.npz` (SHA-256 `88dc2cd424e3f42a7974deb2c30e714150a2958240a7a268c7ab146661c677b6`)
the settings q4_cpu and f16_cpu are bit-for-bit identical to q4_gpu and f16_gpu for all 118 prompts (largest difference 0.0), at 0.3 s and 0.5 s per
report, against about 2 s per report for the CPU-only run of the paper's deployment check on the same laptop. `get_human_vectors.py` started
the CPU settings with `-ngl 0` only; this llama.cpp build still sends the large matrix work of each prompt to the GPU. The CPU rows of
`results_human_pilot.md` (0.0% of records changed) are therefore void and must not be reported. Re-run with `get_cpu_vectors.py`
(CPU-only llama.cpp copy `D:\llama_cpu_edgesar_v1_1` when present, `CUDA_VISIBLE_DEVICES=-1`, nvidia-smi check, speed warning), saved to a new
file `human_vectors_cpu.npz`; the GPU vectors are kept. The frozen `analyze.py` is then run unchanged on a file that joins the GPU arrays of the
first file with the CPU arrays of the second.

**D7 (14 Dec 2026). Post hoc exploratory check, not in the plan.** The frozen analysis turned about 60% of the action messages into NO_ACTION
for every reader (including TF-IDF and the rules). Inspection showed the cause: the frozen landmark matcher (`baselines._mentioned_landmarks`)
looks for landmark names with exact upper/lower case ("Canal Lock"), and human writers typed "canal lock". `explore_posthoc.py` reports
(1) the action head alone, before the matcher, and (2) all readers with a matcher that ignores case. Both were written after the frozen
results were seen; they are exploratory and must be labelled post hoc wherever they are used. The frozen results stay the primary ones.

**D8 (planned, 14 Dec 2026).** No helper agreed to label. If no second labeller is found, labeller A (the researcher, who is not a writer of
any analysed message) labels alone, and the second source is the card's intended label: agreement (Cohen's kappa per field) between the two
is reported, messages where both agree form the settled set, and every result says "one labeller plus card intent", not "two independent
labellers".

| File added after the first extraction | SHA-256 |
|---|---|
| get_cpu_vectors.py | `06ca879f6e1de61d441f60f09ea43bbdf0cf237ca7bef15b4298bfe75a403b22` |
| RUN_CPU_ONLY.bat | `41b93314ccaef33b1b85818a8d5a6db38f1bcb4ee5da8bb73237cf881ebd4316` |
| explore_posthoc.py (post hoc) | `c3e0e32a850cf98a6c0ace6ddb23d3d2978297409aca674f4dc964624930cccd` |
| human_vectors.npz (first run) | `88dc2cd424e3f42a7974deb2c30e714150a2958240a7a268c7ab146661c677b6` |

## Second update (14 Dec 2026, about 22:30)

**D6, done.** The CPU-only re-run finished on the laptop (`human_vectors_cpu.npz`, SHA-256 `ca8caffa72c21f75...`): CPU-only llama.cpp copy
`D:\llama_cpu_edgesar_v1_1`, GPU hidden, nvidia-smi showed no GPU use, 1.95 s (Q4) and 4.66 s (FP16) per report. No CPU row equals a GPU row;
median cosine CPU vs GPU 0.9985 (Q4) and 0.99998 (FP16). The frozen `analyze.py` (unchanged, SHA-256 `25be7154...`) was run on
`human_vectors_joined.npz` (GPU arrays of the first file, CPU arrays of the second). The void first-run results are kept as
`results_human_pilot_RUN1_cpu_void.md/.json`.

**D8, outcome.** The two labelling files returned on 14 Dec (LABELLER_A/B_messages_labeled.xlsx) are identical in all 110 rows, including the
11 notes word for word and the 11 "unsure" marks, and both were last saved by a program (openpyxl) at the same second. They cannot count as two
independent labellers and are not used. As planned in D1, the pilot uses the card records as the reference and says so everywhere.
(For information only: their actions equal the card action for 99 of 110 messages.)

**D9 (14 Dec 2026).** At the first author's decision, the exploratory pilot is reported in the draft paper (v2.26, Section V-N; supplement S-E)
that goes to the supervisors on 15 Dec 2026, before they have accepted the revised ethics declaration; the protocol said results would wait
for their answer. The draft's Ethics Statement and the email say this plainly, and the section is removed before journal submission if the
declaration is not accepted. `explore_posthoc_v2.py` (SHA-256 `722ef361...`) produced Table 9 of the paper and Tables S11 to S15.

