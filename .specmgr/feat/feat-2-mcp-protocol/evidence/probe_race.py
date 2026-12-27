import json
import subprocess
import threading
import time

CMD = [
    "uvx",
    "--from",
    "biz-dfch-asdste100mcp>=2.0.0",
    "asdste100-mcp",
    "--file",
    "/home/user/src/biz.dfch.AsdSte100TechnicalWords/src/biz/dfch/asdste100technicalwords/data/vocab-ears.jsonl",
    "--file",
    "/home/user/src/biz.dfch.AsdSte100TechnicalWords/src/biz/dfch/asdste100technicalwords/data/cpre-glossary-en.jsonl",
    "--file",
    "/home/user/src/biz.dfch.AsdSte100TechnicalWords/src/biz/dfch/asdste100technicalwords/data/vocab-rfc2119.jsonl",
    "--file",
    "/home/user/src/biz.dfch.AsdSte100TechnicalWords/src/biz/dfch/asdste100technicalwords/data/vocab-google-style-guide.jsonl",
]


def run(label, msgs, gap_after_spawn):
    print(f"\n########## {label} ##########", flush=True)
    t0 = time.time()
    proc = subprocess.Popen(
        CMD, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, bufsize=1
    )
    res = []

    def reader():
        for line in proc.stdout:
            line = line.strip()
            if line:
                res.append((time.time() - t0, line))

    threading.Thread(target=reader, daemon=True).start()

    def send(o):
        proc.stdin.write(json.dumps(o) + "\n")
        proc.stdin.flush()

    # wait gap_after_spawn seconds (simulate server still starting), then send msgs back-to-back
    time.sleep(gap_after_spawn)
    tb = time.time() - t0
    for m in msgs:
        send(m)
    print(f"sent at t={tb:.2f}s", flush=True)
    time.sleep(12)
    proc.terminate()
    try:
        proc.wait(timeout=5)
    except Exception:
        proc.kill()
    for dt, line in res:
        print(f"  [resp t={dt:.2f}s] {line[:400]}", flush=True)
    if not res:
        print("  (no responses)", flush=True)


INIT = {
    "jsonrpc": "2.0",
    "id": 2,
    "method": "initialize",
    "params": {"protocolVersion": "2025-11-25", "capabilities": {}, "clientInfo": {"name": "probe", "version": "1.0"}},
}
INIT_N = {"jsonrpc": "2.0", "method": "notifications/initialized"}
DISC = {"jsonrpc": "2.0", "id": 1, "method": "server/discover", "params": {}}

# A) legacy-only (what protocol:"legacy" does): initialize first, nothing else
run("A) initialize only (legacy)", [INIT, INIT_N], 0)
# B) race: discover + initialize back-to-back immediately (server still starting)
run("B) discover+initialize back-to-back at t=0 (race)", [DISC, INIT, INIT_N], 0)
