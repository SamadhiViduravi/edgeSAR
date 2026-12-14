"""Re-run of the two CPU settings of the human-written pilot, this time with the GPU switched off for real (deviation D6).

Why: in the first run (get_human_vectors.py, 14 Dec) the "CPU" settings used llama-server with -ngl 0 only. That build still sends the big
matrix work of each prompt to the GPU, so the "CPU" vectors came out bit-for-bit identical to the GPU vectors (0.3 s per report instead of
about 2 s on this laptop's CPU). They are not a CPU test.

What this script does differently (the same way as the paper's deployment check, Section V-I):
  * uses the CPU-only copy of llama.cpp D:\\llama_cpu_edgesar_v1_1 (no ggml-cuda.dll) if it exists, otherwise the normal folder;
  * hides the GPU from llama.cpp (CUDA_VISIBLE_DEVICES=-1) in both cases;
  * checks with nvidia-smi that the server process does not use the GPU, and warns if a report takes less than 0.8 s.
Output: human_vectors_cpu.npz (the first file, human_vectors.npz, is not changed) and cpu_vectors_log.txt.
"""
import json
import os
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
PORT = 8096
CPU_DIRS = [Path(r"D:\llama_cpu_edgesar_v1_1")]
SETTINGS = [("q4_cpu", "q4"), ("f16_cpu", "f16")]
LOG = HERE / "cpu_vectors_log.txt"
LIMIT_S = {"q4_cpu": 2700, "f16_cpu": 2700}            # 45 minutes each at most


def say(msg):
    print(msg, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(msg + "\n")


def find_root():
    for p in [HERE, *HERE.parents]:
        if (p / "edgesar_heads").is_dir() and (p / "edgesar_pilot").is_dir():
            return p
    raise SystemExit("Cannot find the research folder (edgesar_heads, edgesar_pilot).")


def port_busy(port):
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", port)) == 0


def wait_ready(url, proc, limit=300):
    t0 = time.time()
    while time.time() - t0 < limit:
        if proc.poll() is not None:
            return False
        try:
            with urllib.request.urlopen(url + "/health", timeout=3) as r:
                if r.status == 200 and b"ok" in r.read():
                    return True
        except Exception:
            pass
        time.sleep(1)
    return False


def gpu_pids():
    """Process ids that use the NVIDIA GPU right now (empty set if nvidia-smi is missing)."""
    try:
        out = subprocess.run(["nvidia-smi", "--query-compute-apps=pid", "--format=csv,noheader"], capture_output=True, text=True, timeout=20)
        return {int(x) for x in out.stdout.split() if x.strip().isdigit()}
    except Exception:
        return None


def main():
    LOG.write_text("", encoding="utf-8")
    root = find_root()
    for p in ("edgesar_heads", "edgesar_pilot", "V1_COMPLETE/scripts", "V1_COMPLETE/apps/api"):
        sys.path.insert(0, str(root / p))
    import numpy as np
    import heads_common as hc
    import llama_server as ls

    items = json.loads((HERE / "prompts.json").read_text(encoding="utf-8"))["items"]
    say("EdgeSAR human-written pilot, CPU-only re-run: %d prompts" % len(items))
    if port_busy(PORT):
        raise SystemExit("Port %d is in use. Close any other llama-server or lab window and run this again." % PORT)
    env = dict(os.environ, CUDA_VISIBLE_DEVICES="-1")
    out = {"ids": np.array([i["id"] for i in items])}
    info = {}
    npz = HERE / "human_vectors_cpu.npz"
    for name, which in SETTINGS:
        say("\n=== %s: %s on the CPU only ===" % (name, which.upper()))
        p = ls.plan(which, root, "http://127.0.0.1:%d" % PORT, cpu=True)
        exe = Path(p["exe"])
        for d in CPU_DIRS:
            if (d / "llama-server.exe").exists():
                exe = d / "llama-server.exe"
                break
        cmd = [str(exe)] + list(p["cmd"][1:])
        has_cuda_dll = (exe.parent / "ggml-cuda.dll").exists()
        try:
            ver = subprocess.run([str(exe), "--version"], capture_output=True, text=True, timeout=60, cwd=str(exe.parent), env=env)
            version = (ver.stdout + ver.stderr).strip().splitlines()[-1] if (ver.stdout + ver.stderr).strip() else "?"
        except Exception as e:
            version = "could not read (%s)" % e
        say("server %s (ggml-cuda.dll in folder: %s; GPU hidden with CUDA_VISIBLE_DEVICES=-1)" % (exe, "yes" if has_cuda_dll else "no"))
        say("version: %s" % version)
        srv_log = open(HERE / ("server_cpuonly_%s.log" % name), "w", encoding="utf-8")
        proc = subprocess.Popen(cmd, stdout=srv_log, stderr=subprocess.STDOUT, cwd=str(exe.parent), env=env)
        try:
            if not wait_ready(p["url"], proc):
                say("the server did not start (see server_cpuonly_%s.log). Skipping this setting." % name)
                continue
            client = hc.EmbedClient(p["url"], timeout=600)
            vecs, toks, secs, on_gpu = [], [], [], False
            t_all = time.time()
            for k, it in enumerate(items, 1):
                t0 = time.time()
                v, ntok = client.embed(it["prompt"])
                secs.append(time.time() - t0)
                vecs.append(np.asarray(v, dtype=np.float32))
                toks.append(ntok or 0)
                if k == 3:
                    pids = gpu_pids()
                    on_gpu = bool(pids) and proc.pid in pids
                    say("  GPU check (nvidia-smi): %s" % ("not available" if pids is None else ("THE SERVER USES THE GPU" if on_gpu else "the server does not use the GPU")))
                if k % 20 == 0 or k == len(items):
                    say("  %d of %d read (%.1f s per report so far)" % (k, len(items), sum(secs) / len(secs)))
                if time.time() - t_all > LIMIT_S[name]:
                    raise RuntimeError("this setting took more than %d minutes; stopped" % (LIMIT_S[name] // 60))
            med = float(np.median(secs))
            fast = med < 0.8
            out[name] = np.stack(vecs)
            info[name] = {"model": str(p["model"]), "exe": str(exe), "version": version, "ngl": 0, "cuda_visible_devices": "-1",
                          "ggml_cuda_dll_in_folder": has_cuda_dll, "server_on_gpu_nvidia_smi": on_gpu, "too_fast_warning": fast,
                          "seconds_median": med, "seconds_p95": float(np.percentile(secs, 95)), "tokens_median": float(np.median(toks)),
                          "rows_seen": client.rows_seen}
            say("  done: median %.2f s per report%s" % (med, "  WARNING: too fast for a CPU; the GPU may still be in use" if fast else ""))
            np.savez_compressed(npz, info=np.array(json.dumps(info)), **out)
        except Exception as e:
            say("  stopped: %s" % e)
        finally:
            proc.terminate()
            try:
                proc.wait(20)
            except Exception:
                proc.kill()
            srv_log.close()
            time.sleep(3)
    say("\nFinished. Settings saved: %s" % ", ".join(info) if info else "\nNothing was saved. Read the lines above.")
    say("File: %s" % npz)


if __name__ == "__main__":
    main()
