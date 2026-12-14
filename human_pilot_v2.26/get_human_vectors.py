"""Step 2 of the human-written pilot (runs on Samadhi's laptop): read every prompt in prompts.json with the paper's two models and save the
hidden vectors. It starts and stops llama-server by itself, one setting at a time, with the paper's settings (V1_COMPLETE/scripts/llama_server.py):

    1. FP16 on the GPU      (the paper's reference setting)
    2. Q4_K_M on the GPU    (the paper's main setting)
    3. Q4_K_M on the CPU    (reviewer request: does the CPU change the records?)
    4. FP16 on the CPU      (if it is too slow or fails, the run still keeps 1 to 3)

Close every other llama-server window before you start (the GPU has only 4 GB). Output: human_vectors.npz and human_vectors_log.txt
in this folder. Nothing in the research folders is changed. Uses the paper's own client (edgesar_heads/heads_common.EmbedClient).
"""
import json
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
PORT = 8095
SETTINGS = [("f16_gpu", "f16", False), ("q4_gpu", "q4", False), ("q4_cpu", "q4", True), ("f16_cpu", "f16", True)]
LOG = HERE / "human_vectors_log.txt"


def say(msg):
    print(msg, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(msg + "\n")


def find_root():
    for p in [HERE, *HERE.parents]:
        if (p / "edgesar_heads").is_dir() and (p / "edgesar_pilot").is_dir():
            return p
    raise SystemExit("Cannot find the research folder (edgesar_heads, edgesar_pilot). Put this folder inside D:\\1 Samadhi UNI\\aFYP\\Claude.")


def port_busy(port):
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", port)) == 0


def wait_ready(url, proc, limit=240):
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


def main():
    LOG.write_text("", encoding="utf-8")
    root = find_root()
    sys.path.insert(0, str(root / "edgesar_heads"))
    sys.path.insert(0, str(root / "edgesar_pilot"))
    sys.path.insert(0, str(root / "V1_COMPLETE" / "scripts"))
    sys.path.insert(0, str(root / "V1_COMPLETE" / "apps" / "api"))
    import numpy as np
    import heads_common as hc
    import llama_server as ls

    items = json.loads((HERE / "prompts.json").read_text(encoding="utf-8"))["items"]
    say("EdgeSAR human-written pilot: %d prompts (%d human messages + reference reports). Research folder: %s" % (len(items), sum(1 for i in items if not i["id"].startswith("ref_")), root))
    if port_busy(PORT):
        raise SystemExit("Port %d is in use. Close any other llama-server or lab window and run this again." % PORT)
    out = {"ids": np.array([i["id"] for i in items])}
    info = {}
    npz = HERE / "human_vectors.npz"
    for name, which, cpu in SETTINGS:
        say("\n=== %s: %s on the %s ===" % (name, which.upper(), "CPU" if cpu else "GPU"))
        try:
            p = ls.plan(which, root, "http://127.0.0.1:%d" % PORT, cpu=cpu)
        except Exception as e:
            say("cannot plan this setting: %s" % e)
            continue
        say("model %s; server %s" % (p["model"], p["exe"]))
        srv_log = open(HERE / ("server_%s.log" % name), "w", encoding="utf-8")
        proc = subprocess.Popen(p["cmd"], stdout=srv_log, stderr=subprocess.STDOUT, cwd=str(Path(p["exe"]).parent))
        try:
            if not wait_ready(p["url"], proc):
                say("the server did not start (see server_%s.log). Skipping this setting." % name)
                continue
            client = hc.EmbedClient(p["url"], timeout=300)
            vecs, toks, secs = [], [], []
            t_all = time.time()
            for k, it in enumerate(items, 1):
                t0 = time.time()
                v, ntok = client.embed(it["prompt"])
                secs.append(time.time() - t0)
                vecs.append(np.asarray(v, dtype=np.float32))
                toks.append(ntok or 0)
                if k % 20 == 0 or k == len(items):
                    say("  %d of %d read (%.1f s per report so far)" % (k, len(items), sum(secs) / len(secs)))
                if name == "f16_cpu" and time.time() - t_all > 1800:
                    raise RuntimeError("FP16 on the CPU is taking more than 30 minutes; stopped (settings 1 to 3 are kept)")
            out[name] = np.stack(vecs)
            info[name] = {"model": str(p["model"]), "exe": str(p["exe"]), "ngl": p["ngl"], "seconds_median": float(np.median(secs)),
                          "seconds_p95": float(np.percentile(secs, 95)), "tokens_median": float(np.median(toks)), "rows_seen": client.rows_seen}
            say("  done: median %.2f s per report" % info[name]["seconds_median"])
            np.savez_compressed(npz, info=np.array(json.dumps(info)), **out)        # saved after every setting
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
