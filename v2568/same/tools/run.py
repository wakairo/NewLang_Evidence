"""命令を1つ流し、出力をそのまま見せ、時間・終了番号・出力・その時のプログラムを1行で残す：python3 run.py LOG PROGRAM CMD…"""
import json, pathlib, subprocess, sys, time
log, prog, cmd = sys.argv[1], pathlib.Path(sys.argv[2]), sys.argv[3:]
t = time.time()
p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
o = []
for l in p.stdout:
    print(l, end="", flush=True); o.append(l)
rc = p.wait()
with open(log, "a") as g:
    g.write(json.dumps({"at": t, "sec": round(time.time() - t, 1), "tool": pathlib.Path(cmd[0]).name, "cmd": cmd, "rc": rc, "text": "".join(o)[-20000:], "src": prog.read_text()}) + "\n")
print(f"[exit {rc}, {time.time() - t:.0f} s]"); sys.exit(rc)
