#!/usr/bin/env python3
"""Which functions rely on an `unchecked`: assurance.py against the lines of the generated C, on the programs of tests/p2557/unchecked.py.
usage: relies.py NEWLANGC UNCHECKED.py WORKDIR"""
import json,os,re,subprocess,sys
compiler,tests,wd=sys.argv[1:]; here=os.path.dirname(os.path.abspath(__file__)); os.makedirs(wd,exist_ok=True)
s=open(tests).read(); end=s.index("\n",s.index('RIGHT["first_proved"]')); sys.argv=["x",compiler,"gcc","none"]; exec(s[:end]); bad=0
for k,(_,_,p) in RIGHT.items():
    if k=="many": continue                       # 5,101 lines of record: slow here
    f=os.path.join(wd,k+".nl"); open(f,"w").write(p); subprocess.run(["python3",os.path.join(here,"..","assurance.py"),"--contracts","check","--out",f+".json",compiler,os.path.join(wd,"w"),f],check=True)
    d=json.load(open(f+".json")); c=subprocess.run([compiler,f],capture_output=True,text=True).stdout; L=p.split("\n")
    fn=lambda l,col:re.findall(r'\bfn (\w+)\(',"\n".join(L[:l-1]+[L[l-1][:col]]))[-1]
    want={fn(int(l2 or l),int(c2 or c1)) for l,c1,l2,c2 in re.findall(r"^/\* unchecked (\d+):(\d+): the (?:author vouches for the target|call at (\d+):(\d+) relies on it) \*/$",c,re.M)}
    got={x["function"] for x in d["items"] if x["status"]=="author"}; sure={x["function"] for x in d["items"] if x["status"] in("static","runtime") and x["about"] not in("stop","boundary")}
    if got!=want or sure&want or d["unknown"]: bad+=1; print(k,"told",sorted(got),"in the C",sorted(want),d["unknown"])
print(len(RIGHT)-1,"programs,",bad,"differ"); sys.exit(bool(bad))
