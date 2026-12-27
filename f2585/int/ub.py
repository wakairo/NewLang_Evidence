# コンパイラ自身をUBSanで組んだ版で、フォルダの .nl を全部流す。使い方: ub.py UBSanの版 普通の版 フォルダ…
import sys,subprocess,os,collections
from concurrent.futures import ThreadPoolExecutor
K,N,*D=sys.argv[1:]
fs=[d+'/'+f for d in D for f in sorted(os.listdir(d))]
def one(f):
    x=subprocess.run([K,f],capture_output=True); y=subprocess.run([N,f],capture_output=True)
    e=x.stderr.decode(errors='replace')
    if 'runtime error' in e: return 'UB '+[l for l in e.split('\n') if 'runtime error' in l][0][:150],f
    return ('同じ' if (x.returncode,x.stdout,x.stderr)==(y.returncode,y.stdout,y.stderr) else '違う'),f
c=collections.Counter()
with ThreadPoolExecutor(4) as p:
    for r,f in p.map(one,fs):
        c[r]+=1
        if r!='同じ' and c[r]<3: print(r,f,flush=True)
print(dict(c))
