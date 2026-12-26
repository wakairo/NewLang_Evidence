"""本体の assert を前から順に消せるだけ消し、同時に残る数を、コンパイラごとに数える。
使い方: greedy.py main 1本目 統合版 ファイル..."""
import re,subprocess,sys,tempfile,os
cs=sys.argv[1:4]; g=re.compile(r"assert\([^;]*\);")
def ok(c,t):
    with tempfile.NamedTemporaryFile("w",suffix=".nl",delete=False) as f: f.write(t)
    r=subprocess.run([c,"--check",f.name],capture_output=True).returncode; os.unlink(f.name); return r==0
for p in sys.argv[4:]:
    t=open(p).read(); m=t.find("fn main("); row=[]
    n=len(g.findall(t[:m]))
    for c in cs:
        if not ok(c,t): row.append("通らない"); continue
        u=t; pos=0; left=[]
        while True:
            x=g.search(u,pos)
            if not x or x.start()>=u.find("fn main("): break
            v=u[:x.start()]+u[x.end():]
            if ok(c,v): u=v; pos=x.start()
            else: left.append(x.group(0)); pos=x.end()
        row.append(str(len(left))); last=left
    print(os.path.relpath(p),n,*row,"残り: "+" ".join(last),sep="\t")
