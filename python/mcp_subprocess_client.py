import subprocess
import json
import threading
import queue
import sys

# Correct MCP directory
MCP_DIR = r"C:\Users\sagni\Github\New folder\MCPDataLakeAgent-main\src"

print(">>> Launching MCP subprocess in:", MCP_DIR)

try:
    proc = subprocess.Popen(
        ["python", "mcp_server.py"],
        cwd=MCP_DIR,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1
    )
    print(">>> MCP subprocess started with PID:", proc.pid)
except Exception as e:
    print(">>> ERROR starting MCP subprocess:", e)
    sys.exit(1)

responses = queue.Queue()

def reader_stdout():
    for line in proc.stdout:
        print("[MCP STDOUT]", line.strip())
        try:
            msg = json.loads(line)
            responses.put(msg)
        except Exception:
            continue

def reader_stderr():
    for line in proc.stderr:
        print("[MCP STDERR]", line.strip())

threading.Thread(target=reader_stdout, daemon=True).start()
threading.Thread(target=reader_stderr, daemon=True).start()

def call_mcp(method: str, params: dict):
    request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": method,
        "params": params
    }

    try:
        proc.stdin.write(json.dumps(request) + "\n")
        proc.stdin.flush()
    except Exception as e:
        print(">>> ERROR writing to MCP:", e)

    return responses.get()
