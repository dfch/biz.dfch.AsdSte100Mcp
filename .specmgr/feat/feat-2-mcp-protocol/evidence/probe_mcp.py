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
proc = subprocess.Popen(
    CMD, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1
)
res = []


def reader():
    for line in proc.stdout:
        line = line.strip()
        if line:
            res.append(line)
            print("STDOUT:", line[:700], flush=True)


threading.Thread(target=reader, daemon=True).start()


def send(o):
    proc.stdin.write(json.dumps(o) + "\n")
    proc.stdin.flush()


send({"jsonrpc": "2.0", "id": 1, "method": "server/discover", "params": {}})
time.sleep(8)
send(
    {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "initialize",
        "params": {
            "protocolVersion": "2025-11-25",
            "capabilities": {},
            "clientInfo": {"name": "probe", "version": "1.0"},
        },
    }
)
time.sleep(8)
print("=== terminate ===", flush=True)
proc.terminate()
try:
    proc.wait(timeout=5)
except Exception:
    proc.kill()
err = proc.stderr.read() if proc.stderr else ""
if err:
    print("=== STDERR tail ===", flush=True)
    print(err[-2500:], flush=True)
print("=== total responses:", len(res), flush=True)
