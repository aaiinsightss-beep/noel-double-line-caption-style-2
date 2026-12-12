"""Run an ExtendScript file in Premiere through the MCP Bridge CEP panel's file queue (copy of the premiere-kinetic-captions runner).
usage: python pr.py script.jsx [timeout_s]   -> prints the script's return value. TIMEOUT = a modal dialog is open in Premiere."""
import json, os, sys, time, uuid
sys.stdout.reconfigure(encoding="utf-8")
B = os.path.join(os.environ['LOCALAPPDATA'], 'Temp', 'premiere-mcp-bridge')
src = open(sys.argv[1], encoding='utf-8').read(); timeout = float(sys.argv[2]) if len(sys.argv) > 2 else 60
cid = uuid.uuid4().hex[:12]; cmd = os.path.join(B, f'command-{cid}.json'); resp = cmd.replace('command-', 'response-')
json.dump({'id': cid, 'script': src, 'timeoutMs': int(timeout*1000)}, open(cmd+'.tmp', 'w', encoding='utf-8')); os.replace(cmd+'.tmp', cmd)
end = time.time() + timeout + 5
while time.time() < end:
    if os.path.exists(resp):
        time.sleep(0.05); r = json.load(open(resp, encoding='utf-8')); os.remove(resp)
        out = r.get('result') if r.get('success') else r; print(out if isinstance(out, str) else json.dumps(out)); sys.exit(0)
    time.sleep(0.1)
try: os.remove(cmd)
except OSError: pass
print('TIMEOUT (modal dialog open in Premiere?)'); sys.exit(1)
