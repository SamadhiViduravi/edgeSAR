"""Online appendix of manuscript draft v2.22: the material that v2.19 had in Appendices A to C and that v2.20 to v2.22 keep only in the
repository (prompt template, Tables S1-S6, definitions of the analyses of Section V-M), built from the v2.19 LaTeX source so that every
number is the one that v2.19 printed, plus Section S-D (new in v2.22): definitions and Tables S7 and S8, made from the result files of
exploratory_v2.22/ (shortlist_failures.json, fw_analysis.json, fw_upper_bound.json, cpu_replay.json).
    python make_online_appendix_v222.py
"""
import json
import re
import subprocess
from pathlib import Path

B = Path("/home/claude/v215")
SRC = (B / "texp" / "EdgeSAR_IEEE_Access_v219.tex").read_text(encoding="utf-8")
OUT = B / "online_appendix"
OUT.mkdir(exist_ok=True)


def table_block(label, new_label):
    i = SRC.index("\\label{%s}" % label)
    a = SRC.rindex("\\begin{table*}", 0, i)
    b = SRC.index("\\end{table*}", i) + len("\\end{table*}")
    t = SRC[a:b].replace("\\begin{table*}[!tp]", "\\begin{table}[!htbp]").replace("\\end{table*}", "\\end{table}")
    return t.replace("\\label{%s}" % label, "\\label{%s}" % new_label)


def para(prefix):
    hits = [l for l in SRC.split("\n") if l.startswith(prefix)]
    assert len(hits) == 1, prefix
    return hits[0]


# prompt template (v2.19 Appendix A), without its section heading
a = SRC.index("\\section*{Appendix A: Prompt Template}") + len("\\section*{Appendix A: Prompt Template}")
b = SRC.index("\\section*{Appendix B: Additional Tables}")
prompt = SRC[a:b].replace(" \\textit{Text drafted with Claude \\cite{bAI}; see Acknowledgment.}", "")

# definitions (v2.19 Appendix C) and the recalibration equation (v2.19 Section V-J.8)
defs = [para("\\textbf{Label-using adaptations (Table C1).}"), para("\\textbf{Unlabeled budget (Table C2).}"),
        para("\\textbf{Field substitution (Table C3).}"), para("\\textbf{Robustness (Table C4).}")]
recal = SRC[SRC.index("\\textbf{8. A decision-level recalibration comparator.}"):]
recal = recal[:recal.index("Both start from offsets of 0 and scales of 1 and are fitted with SciPy's L-BFGS-B routine")]
recal = recal + ("Both start from offsets of 0 and scales of 1 and are fitted with SciPy's L-BFGS-B routine (the bound-constrained variant of "
                 "L-BFGS), with no bounds set; the penalty weight was set once, without tuning.")
recal = recal.replace("\\textbf{8. A decision-level recalibration comparator.}", "\\textbf{Recalibration comparators (Section V-J.5 of the paper).}")
recal = recal.replace("\\label{eq:7}", "\\label{eq:S1}").replace("the \\(w_{h,k}\\) of (2)", "the \\(w_{h,k}\\) of (2) of the paper")

body = "\n\n".join(defs)
MAP = (("Table C1", "Table S5"), ("Table C2", "Table A1 of the paper"), ("Table C3", "Table S6"), ("Table C4", "Table A2 of the paper"),
       ("Section V-J.8", "Section V-J.5"), ("as in (7) with", "as in (S1) with"), ("Section V-F", "Section V-F of the paper"),
       ("those of Table 4", "those of Table 4 of the paper"), ("Section IV-A", "Section IV-A of the paper"),
       ("the map of Table 4", "the map of Table 4 of the paper"), ("Section V-M.10", "Section V-M.3 of the paper"))
for o, n in MAP:
    body = body.replace(o, n)
body = body.replace(" \\textit{Text drafted with Claude \\cite{bAI}; see Acknowledgment.}", "")
body = body.replace("\\cite{b57}", "[57]").replace("\\cite{b58}", "[58]")
recal = recal.replace("\\cite{b55}", "[56]")

tabs1 = [table_block("tab9", "tabS1"), table_block("tab12", "tabS2"), table_block("tab10", "tabS3"), table_block("tab11", "tabS4")]
tabs2 = [table_block("tabC1", "tabS5"), table_block("tabC3", "tabS6")]
tabs = "\n\n".join(tabs1 + tabs2)
for o, n in (("Table 5", "Table 5 of the paper"), ("Table 4", "Table 4 of the paper"), ("(Section V-M.10;", "(Section V-M.3 of the paper;")):
    tabs = tabs.replace(o, n)

# ---------------------------------------------------------------- Section S-D (new in v2.22)
O = B / "v222" / "out"
SL = json.loads((O / "shortlist_failures.json").read_text())
FW = json.loads((O / "fw_analysis.json").read_text())
UB = json.loads((O / "fw_upper_bound.json").read_text())
CPU = json.loads((O / "cpu_replay.json").read_text())
NM = {"rawp": "unchanged", "recp": "recentering", "alnp": "map", "plp": "pseudo-labels", "coral": "CORAL", "proc": "Procrustes"}
LVN = {"L": "low", "M": "medium", "H": "high"}


def kept(c):
    return "%s + %s (%.2f)" % (NM[c["kept"][0]], NM[c["kept"][1]], c["excess_pp"])


def sgn(x):
    return ("+%.2f" % x) if x >= 0 else ("$-$%.2f" % -x)


rows7 = []
for key, c in SL["conditions"].items():
    T, st, lev = key.split()
    f = FW["per_condition"][key]
    rows7.append("%s, %s, %s & %s & %s & %s & %.2f & %.2f / %.2f & %.2f / %.2f \\\\" % (
        T.replace("_K_M", ""), st, LVN[lev], NM[c["check"]["best"]], kept(c["check"]), kept(c["flips"]), c["fixed"]["excess_pp"],
        f["spearman"]["field_weighted"], f["spearman"]["check"], f["field_weighted_pick_loss_pp"], f["check_pick_loss_pp"]))
W = FW["weights_per_load"]
WP = FW["weights_pooled"]
PS = FW["pooled_summary"]["field_weighted"]
tabS7 = r"""\begin{table}[!htbp]
\caption{Shortlists of two label-free options and the field-weighted rival on set C, per condition of Table 7 of the paper (post hoc;
Section V-M.8 of the paper). In parentheses: excess, i.e. the true penalty of the better option kept minus that of the best of the six
label-free options (pp). Pick loss: true penalty of the option with the smallest score minus that of the best (pp).}
\label{tabS7}
\centering\footnotesize
\setlength{\tabcolsep}{3pt}
\begin{tabular}{>{\raggedright\arraybackslash}p{0.13\textwidth}>{\raggedright\arraybackslash}p{0.10\textwidth}>{\raggedright\arraybackslash}p{0.185\textwidth}>{\raggedright\arraybackslash}p{0.185\textwidth}>{\raggedleft\arraybackslash}p{0.09\textwidth}>{\raggedleft\arraybackslash}p{0.11\textwidth}>{\raggedleft\arraybackslash}p{0.11\textwidth}}
\hline
\textbf{Target, set, load} & \textbf{Best label-free option} & \textbf{Check: two smallest (excess)} & \textbf{Flips: two smallest (excess)} & \textbf{Fixed pair: excess} & \textbf{Spearman: field-weighted / check} & \textbf{Pick loss: field-weighted / check} \\
\hline
""" + "\n".join(rows7) + r"""
\hline
\end{tabular}
\end{table}"""

mi, sh, ch, pa, acc = CPU["missed"], CPU["missed_share_pct"], CPU["records_changed_gpu_to_cpu"], CPU["paired"], CPU["record_accuracy_pct"]
r8 = []
for arm, lab in (("unchanged", "FP16 classifier unchanged"), ("map", "Label-free map"), ("retrained", "Q4 heads retrained (1,000 labels)")):
    r8.append("%s & %.2f (%d) & %.2f (%d) & %d & %.2f / %.2f \\\\" % (lab, sh[arm + " GPU"], mi[arm + " GPU"], sh[arm + " CPU"], mi[arm + " CPU"],
                                                                    ch[arm], acc[arm + " GPU"], acc[arm + " CPU"]))
r8.append("FP16 classifier on FP16 vectors & %.2f (%d) & - & - & %.2f \\\\" % (sh["FP16"], mi["FP16"], acc["FP16"]))
r8.append("Gold records & %.2f (%d) & - & - & - \\\\" % (sh["gold"], mi["gold"]))
r8b = ["%s & %s (%s to %s) \\\\" % (k[0].upper() + k[1:], sgn(v["diff_pp"]), sgn(v["ci95"][0]), sgn(v["ci95"][1])) for k, v in pa.items()]
tabS8 = r"""\begin{table}[!htbp]
\caption{CPU replay (exploratory; Section V-M.6 of the paper): deployment run A of Section V-I (400 style-B development reports, the 20
episodes of the run at medium load, %d incidents). Missed share in percent (missed incidents); upper part per arm and backend, lower part
paired differences over the 20 episodes with 95\%% paired episode-bootstrap intervals (10,000 resamples, seed 7).}
\label{tabS8}
\centering\footnotesize
\begin{tabular}{>{\raggedright\arraybackslash}p{0.34\textwidth}>{\raggedleft\arraybackslash}p{0.13\textwidth}>{\raggedleft\arraybackslash}p{0.13\textwidth}>{\raggedleft\arraybackslash}p{0.14\textwidth}>{\raggedleft\arraybackslash}p{0.14\textwidth}}
\hline
\textbf{Arm} & \textbf{Missed, GPU vectors} & \textbf{Missed, CPU vectors} & \textbf{Records changed GPU to CPU (of 400)} & \textbf{Record accuracy GPU / CPU (\%%)} \\
\hline
""" % CPU["incidents"] + "\n".join(r8) + r"""
\hline
\end{tabular}

\vspace{6pt}
\begin{tabular}{>{\raggedright\arraybackslash}p{0.50\textwidth}>{\raggedleft\arraybackslash}p{0.30\textwidth}}
\hline
\textbf{Paired difference (missed share)} & \textbf{pp (95\% CI)} \\
\hline
""" + "\n".join(r8b) + r"""
\hline
\end{tabular}
\end{table}"""

sd = (r"""\section*{S-D. Shortlists, a field-weighted rival and the CPU replay (Sections V-M.6 and V-M.8)}

\textbf{Shortlists (Table S7).} For each of the 12 conditions of Table 7 of the paper, the six label-free options (unchanged,
recentering, map, pseudo-label retraining, CORAL and Procrustes) were ordered by the check penalty or by the share of changed records
(flips), or taken as the fixed pair of the map and pseudo-label retraining. The excess of a shortlist is the true penalty of its better
member minus the smallest true penalty of the six. The fixed pair had the two smallest true penalties in 4 of the 6 conditions of the
earlier run of the same frozen script on the first confirmation's sets A and B (Q4\_K\_M; in the other two, Procrustes was one of the
two best). Source: the saved outputs of the single frozen run; nothing was refitted. Post hoc (Table 7 was known).

\textbf{Field-weighted disagreement score.} The 39 candidates of each target were rebuilt by executing, unchanged, the block of the
frozen script that fits them (same code and seeds); their whole-record flips, sensor flips and accuracy drops equal the saved values in
all 468 set-C and 234 set-A/B candidate-condition rows. For each candidate and set, $a$ is the share of reports (in percent) whose action
differs from the old record, $s$ the share whose action agrees and whose sensor differs, and $p$ the same for the priority (the landmark
and the incident link come from the shared text parser, so a record changes exactly when one of the three changes). The score is
$w_a a + w_s s + w_p p$, with non-negative least-squares weights fitted for each load on the 78 candidate-set pairs of sets A and B
(true penalties of the earlier run; shares and penalties centered within each set) and then frozen: low load (%.3f, %.3f, %.3f), medium
(%.3f, %.3f, %.3f), high (%.3f, %.3f, %.3f) pp of true penalty per percentage point of reports. With one set of weights pooled over the
loads (%.3f, %.3f, %.3f), the Spearman correlation on set C was %.2f to %.2f, lower than the check's in %d of 12 conditions. With weights
refitted by least squares on each set-C condition itself (optimistic), it was %.2f to %.2f, lower than the check's in %d of 12.

\textbf{The two failures.} The map minus pseudo-label retraining in missed share, paired by episode, under the old records (check) and
under gold records (true), with 95\%% paired episode-bootstrap intervals (10,000 resamples, seed 7). A correction is a report whose
candidate record equals the gold record while the old record does not; a record made wrong is the reverse.

\textbf{CPU replay (Table S8).} Deployment run A of Section V-I: 400 style-B development reports in the 20 episodes of the run
(medium load, arrival seed 1, bounded CBBA). The FP16 heads, the map and the 1,000-label Q4 heads of this setting were refitted with the
functions and seed of the export script (the folded map equals the shipped classifier file exactly). On the CPU vectors saved by the run,
the map's records equal the run's 400 live records, and replaying the map's records gives the run's 65 (GPU vectors) and 66 (CPU vectors)
missed incidents.
""" % (W["L"][0], W["L"][1], W["L"][2], W["M"][0], W["M"][1], W["M"][2], W["H"][0], W["H"][1], W["H"][2], WP[0], WP[1], WP[2],
       PS["spearman_min"], PS["spearman_max"], FW["pooled_summary"]["check_above_field_weighted"], UB["in_sample_min"], UB["in_sample_max"],
       UB["check_higher"]))

doc = r"""\documentclass[10pt]{article}
\usepackage[letterpaper,margin=0.75in]{geometry}
\usepackage[T1]{fontenc}
\usepackage{mathptmx}
\usepackage{amsmath,amssymb}
\usepackage{array}
\usepackage{url}
\usepackage{needspace}
\usepackage{float}
\renewcommand{\thetable}{S\arabic{table}}
\renewcommand{\theequation}{S\arabic{equation}}
\setlength{\parskip}{4pt}
\begin{document}
\begin{center}
{\large\bfseries Online appendix}\\[4pt]
Adapting a Hidden-State Task Classifier to a 4-Bit Language Model: Missed Incidents and a Label-Free Check in Simulated Multi-UAV Rescue\\[2pt]
S.\,V. Dissanayake, A. Aponso, M. Edirisooriya --- manuscript draft v2.22 (repository tag paper-v2.22)
\end{center}

This appendix holds the material that the manuscript cites as Tables S1 to S8, the prompt template and the definitions of the further
exploratory checks of Section V-M. Section, table, equation and reference numbers without the prefix S refer to the manuscript. Every
analysis here is exploratory (not pre-specified). The result files behind each table are listed in \texttt{PAPER\_MANIFEST\_v2.22.md}.
Text drafted with Claude (Anthropic); see the Acknowledgment of the manuscript.

\section*{S-A. Prompt template}
""" + prompt + r"""

\section*{S-B. Exploratory analyses of the first confirmation (Section V-J)}

Tables S1 to S4 give details of Section V-J.

\section*{S-C. Further exploratory checks (Section V-M)}

""" + body + "\n\n" + recal + r"""

Tables S5 and S6 give details of Sections V-M.1 and V-M.4; Tables A1 and A2 of the manuscript those of Sections V-M.3, V-M.5 and V-M.7.

""" + sd + r"""

\clearpage
""" + tabs + "\n\n" + tabS7 + "\n\n" + tabS8 + r"""

\end{document}
"""
assert "\\cite{" not in doc.replace("\\cite{b", "@@"), "unresolved citation"
left = re.findall(r"\\cite\{[^}]*\}", doc)
assert not left, left
(OUT / "ONLINE_APPENDIX_v2.22.tex").write_text(doc, encoding="utf-8")
for k in range(2):
    subprocess.run(["pdflatex", "-interaction=nonstopmode", "ONLINE_APPENDIX_v2.22.tex"], cwd=OUT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
log = (OUT / "ONLINE_APPENDIX_v2.22.log").read_text(errors="replace")
print([l for l in subprocess.run(["pdfinfo", str(OUT / "ONLINE_APPENDIX_v2.22.pdf")], capture_output=True, text=True).stdout.splitlines() if l.startswith("Pages")])
for l in log.splitlines():
    if l.startswith("!") or "undefined" in l or ("Overfull" in l and "too wide" in l):
        print("LOG:", l)
