#!/usr/bin/env python3
"""M's five questions on `same.nl` (#2677, 8308765068), asked of the tool as it is (../b/assurance.py). usage: five.py NEWLANGC. left.nl is the version before, new.nl is M's same.nl."""
import json, os, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); TOOL = H + "/../b/assurance.py"; cc = os.path.abspath(sys.argv[1]); d = tempfile.mkdtemp()
def run(*a): return json.loads(subprocess.run([sys.executable, "-B", TOOL, *a], capture_output=True, text=True, check=True).stdout)
old = run("record", cc, H + "/left.nl"); json.dump(old, open(d + "/old.json", "w")); open(d + "/p.txt", "w").write("the size stays\n"); json.dump([run("pin", d + "/old.json", "grow", "answer", "--proof", d + "/p.txt")], open(d + "/PROOFS.json", "w"))
D = run("diff", d + "/old.json", cc, H + "/new.nl", "--proofs", d + "/PROOFS.json", "--json"); rows = lambda f, g: sorted({r["after"] for r in D["rows"] if r["function"] == f and r["ground"] == g})
print("S1 grow の約束の証明", [p["after"] for p in D["proofs"]], "、grow の答えの行", rows("grow", "unverified"), "| あるべき答え 再検査")
print("S2 go の答えの行", rows("go", "unverified"), "| あるべき答え 情報不足")
print("S3 聞く入口が無い（「示し直せた」と渡しても、go の答えの行は変わらない） | あるべき答え 維持")
print("S4 push の行", rows("push", "static"), "| あるべき答え 維持"); print("S5 go のメモリの行", rows("go", "static"), "| あるべき答え 維持")
