"""書いたプログラムの assert と守りの if を1つずつ消し、消しても通るかを、3つのコンパイラで見る。
使い方: drop.py main 1本目 統合版 ファイル... > 表"""
import re,subprocess,sys,tempfile,os
cs=sys.argv[1:4]
g=re.compile(r"assert\([^;]*\);|if \([^{}]*\) \{ return [^{}]*; \} else \{ unit \};")
def ok(c,t):
    with tempfile.NamedTemporaryFile("w",suffix=".nl",delete=False) as f: f.write(t)
    if "export(c)" in t: r=subprocess.run([c,"--emit-c-library",f.name+".o",f.name],capture_output=True).returncode; [os.unlink(f.name+".o"+x) for x in(".c",".h") if os.path.exists(f.name+".o"+x)]
    else: r=subprocess.run([c,"--check",f.name],capture_output=True).returncode
    os.unlink(f.name); return r==0
for p in sys.argv[4:]:
    t=open(p).read(); m=t.find("fn main("); end=m if m>=0 else len(t)
    if not ok(cs[2],t): print(p,"-","通らない",sep="\t"); continue
    for x in g.finditer(t):
        if x.start()>=end: continue
        if '==' in x.group(0) and x.group(0).startswith('assert') and 'len(' not in x.group(0): continue  # 試験の期待値
        u=t[:x.start()]+t[x.end():]
        print(p,"".join("1" if ok(c,u) else "0" for c in cs),x.group(0),sep="\t")
