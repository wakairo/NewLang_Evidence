import subprocess,re,sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'.')
import os
src=open('../cost/deep.py').read(); src=src[:src.index("open('drv.c'")].replace("open('parser.nl')","open('../cost/parser.nl')")
exec(src)
fill=open('fill.nl').read()
B=[65536,524288,1<<20,4<<20]; S=[128<<10,512<<10,1<<20,8<<20]
D=[100,300,500,700,1000,1500,2000,3000,5000,7000,10000,15000,20000,30000,50000,100000,200000]
P['塗りつぶし（盤面の1辺）']=fill.replace('SIZE','DEPTH')
def one(a):
    name,cc,o,b=a; k=re.sub(r'\W','_',f'{list(P).index(name)}{cc}{o}{b}'); lo=0
    for d in ([16,32,50,70,100,150,200,300,400] if '辺' in name else D):
        t=P[name].replace('DEPTH',str(d))
        open(f't{k}.nl','w').write(t); r=subprocess.run(['/tmp/b/r5',f't{k}.nl'],capture_output=True,text=True); assert r.returncode==0,(name,r.stderr)
        open(f't{k}.c','w').write(r.stdout.replace('int main(void)','int pank_main(void)'))
        subprocess.run([cc,'-std=c17','-w',o,f'-DNEWLANG_RECURSION_STACK={b}',f't{k}.c','../cost/drv.c','-lpthread','-o',f't{k}'],check=True)
        r=subprocess.run([f'./t{k}',str(256<<20)],capture_output=True,text=True)
        if r.returncode: assert 'recursion limit' in r.stderr,(a,r); break
        lo=d
    # with the budget reached, which stacks hold?
    held=[s>>10 for s in S if 'recursion limit' in subprocess.run([f'./t{k}',str(s)],capture_output=True,text=True).stderr] if r.returncode else '-'
    return name,cc,o,b>>10,lo,held
W=[(n,c,o,b) for n in P for c in('gcc-14','clang') for o in('-O0','-O2') for b in B]
with ThreadPoolExecutor(4) as x:
    for r in x.map(one,W): print(*r,flush=True)
