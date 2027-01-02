# 2つのコンパイラのCを、ASanとUBSanつきで動かし、終了コードと出力を比べる
import sys,subprocess,os,tempfile,collections
from concurrent.futures import ThreadPoolExecutor as T
def run(b,f,d):
    c=f'{d}/{b}.c'
    if subprocess.run([f'/home/user/build/{b}/newlangc','--emit-c17-to',c,f],capture_output=True).returncode: return 'C無し'
    x=f'{d}/{b}'; p=subprocess.run(['gcc-14','-std=c17','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all',c,'-o',x],capture_output=True,text=True)
    if p.returncode: return 'gcc '+p.stderr[:200]
    try: r=subprocess.run([x],capture_output=True,timeout=10); return r.returncode,r.stdout[:200],r.stderr[:120]
    except subprocess.TimeoutExpired: return '時間'
def one(f):
    with tempfile.TemporaryDirectory() as d: return f,run(sys.argv[2],f,d),run(sys.argv[3],f,d)
C=collections.Counter()
with T(3) as e:
    for f,a,b in e.map(one,[l.strip() for l in open(sys.argv[1])]):
        C[('同じ' if a==b else '違う',str(b)[:60])]+=1
        if a!=b: print('違う',f,a,b)
for k in C.items(): print(*k)
