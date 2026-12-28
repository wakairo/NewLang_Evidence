"""検査が通る物は、Cにもなるか（main 8d58c902 の欠陥、#2596）。python3 bothways.py 基準 候補 I N
公開の全件で、--check と --emit-c-library（export(c) がある物）と --emit-c17-to（main がある物）の終了コードを、基準とも、互いとも比べる"""
import sys,glob,subprocess,re,collections,tempfile,os
from concurrent.futures import ThreadPoolExecutor
A,B,I,N=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); fs=(sorted(glob.glob('/tmp/pool/*.nl'))+sorted(glob.glob('/tmp/trk/*.nl')))[I::N]; D=tempfile.mkdtemp()
def rc(*a):
    try: return subprocess.run(a,capture_output=True,timeout=120).returncode
    except subprocess.TimeoutExpired: return 'T'
def one(f):
    t=open(f,errors='replace').read(); r=[]
    for j,k in enumerate((A,B)):
        o=f'{D}/{os.path.basename(f)}{j}'; x=[rc(k,'--check',f)]
        x.append(rc(k,'--emit-c-library',o,f) if 'export(c)' in t and 'extern(c)' not in t else None)
        x.append(rc(k,'--emit-c17-to',o+'.c',f) if re.search(r'\bfn main\(',t) else None); r.append(x)
        subprocess.run(['rm','-rf',o,o+'.c',o+'.h'])
    return f,r
c=collections.Counter()
with ThreadPoolExecutor(4) as p:
    for f,(a,b) in p.map(one,fs):
        for w,x,y in zip(('検査','ライブラリ','プログラム'),a,b):
            if x is None: continue
            k=f'{w} 同じ' if x==y else f'{w} {x}→{y}'; c[k]+=1
            if x!=y: print(k,f)
        for w,y in zip(('ライブラリ','プログラム'),b[1:]):
            if y is not None and (y==0)!=(b[0]==0): c[f'候補：検査 {b[0]}、{w} {y}']+=1; (c[f'候補：検査 {b[0]}、{w} {y}']<4) and print(f'候補 検査{b[0]} {w}{y}',f)
print(dict(c))
