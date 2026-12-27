#!/usr/bin/env python3
"""For a function that fails in alone.py: put back the body of one callee at a time, and see which one is enough.
usage: need.py <newlangc> <workdir> <mode> program.nl function"""
import sys,subprocess,re
from havoc import Prog,No
cc,wd,mode,path,fn=sys.argv[1:]; src=open(path).read(); p=Prog(src); f=next(x for x in p.fn if x["name"]==fn)
def able(x):
    try: p.body(x,mode); return True
    except No: return False
ok=[x["name"] for x in p.fn if x["name"] not in("main",fn) and not x["pre"].startswith("export") and able(x)]
cal=[n for n in ok if re.search(r'\b'+n+r'\s*\(',p.b[f["o"]:f["e"]])]
def go(keep):
    q=Prog(src); o=f"{wd}/need.nl"; open(o,"w").write(q.text([(x,mode) for x in q.fn if x["name"] in ok and x["name"] not in keep]))
    r=subprocess.run([cc,"--errors=one","--check",o],capture_output=True,text=True); return r.returncode,(r.stdout+r.stderr).split("\n")[0].replace(o+":","")[:120]
print(fn,"calls",cal); print(" none",go([])); print(" all direct callees",go(cal))
for c in cal:
    r=go([c]); 
    if r[0]==0: print("  enough:",c)
