"""Input and output paths of the v2.22 exploratory analyses. Defaults are the paths of the analysis machine; set the environment
variables to your own copies. Hidden vectors are not redistributed (Llama 3.2 Community License): re-create them with the extraction
scripts of the repository (fresh_confirmation, check_confirmation/extract_c.py, deployment_check/deploy_bench.py)."""
import os
from pathlib import Path

_E = os.environ.get
REPO = Path(_E("EDGESAR_REPO", "/home/claude/v215/repo"))                      # this repository (check_confirmation/, deployment_check/)
ROOT = Path(_E("EDGESAR_ROOT_DIR", "/home/claude/v215/ROOT"))                   # study workspace (edgesar_pilot, edgesar_heads, edgesar_shield, repair_package)
FRESH_CASES = Path(_E("EDGESAR_FRESH_CASES", "/home/claude/v215/c1/cases_fresh.jsonl"))          # first confirmation, sets A and B
FRESH_VECTORS = Path(_E("EDGESAR_FRESH_VECTORS", "/home/claude/v215/fresh_vec"))                # f16_prefix.npy, Q4_K_M_prefix.npy, case_ids.json
VECTORS_C = Path(_E("EDGESAR_VECTORS_C", "/mnt/user-data/uploads/Claude/edgesar_checkC_2026-11-26/vectors_C"))   # set C (and dev Q3)
CPU_VECTORS = Path(_E("EDGESAR_CPU_VECTORS", "/mnt/user-data/uploads/Claude/edgesar_shield/submission/DEPLOYMENT_CHECK/out/"
                                             "A_cpu_mmap_ctx4096_400reports/live_vectors_q4_prefix.npy"))  # deployment run A
OUT = Path(_E("EDGESAR_OUT_V222", str(Path(__file__).resolve().parent / "out")))
OUT.mkdir(parents=True, exist_ok=True)
