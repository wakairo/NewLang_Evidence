"""Cost of the program that the compiler copy emitted, on V's fixed driver and line (v2480/pank/cost.py at a4be63984c54).
usage: bench.py COST.py V2480 BM.c N REPS CPU"""
import sys,re,os,pathlib,statistics as st,subprocess,tempfile,random
cost,V,bm,N,REPS,CPU=sys.argv[1:]; N=int(N); REPS=int(REPS)
src=open(cost).read(); V=pathlib.Path(V)
ns={'V':V,'pathlib':pathlib}; exec(src[src.index("DRV = r'''"):src.index("MOVE = '''")],ns); DRV=ns['DRV']
i=src.index('    CS = r"""'); j=src.index('    CJOIN = '); k=src.index('    CEND = '); l=src.index('    VERS = [VERS[0]')
import textwrap
exec(src[i:j].replace('    CS =','CS =').replace('    CDIRECT =','CDIRECT ='),ns); exec(src[k:l].replace('    CEND =','CEND ='),ns)
def niche(s):
    T=re.search(r'typedef struct \{ uint8_t tag; union \{ uintptr_t some; \}; \} (nl_type_\d+);',s); t=T.group(1)
    s=s.replace(T.group(0),f'typedef struct {{ uintptr_t some; }} {t};'); s=re.sub(r'_Static_assert\((sizeof|offsetof)\(nl_type_.*\n','',s)
    s=s.replace('{.tag = 1}','{0}').replace('{.tag = 2, .some','{.some'); s=re.sub(r'nl_trial_\d+\.tag = 2; ','',s)
    s=re.sub(r'([\w.>-]+?)\.tag == (\d)',r'((\1.some ? 2 : 1) == \2)',s); s=re.sub(r'([\w]+)\.tag\)',r'\1.some ? 2 : 1)',s)
    assert '.tag' not in s,re.search(r'.*\.tag.*',s).group(0); return s
def pank(s):
    f=re.findall(r'^static [\w ]+? (nl_fn_\d+)\(.*\);$',s,re.M)
    ins,rem_node,app,find,rem,rall,prn,count,move,clear,serve,main=f
    body=lambda g: re.search(r'^static [\w ]+? '+g+r'\([^;]*?\)\n\{.*?^\}',s,re.M|re.S).group(0)
    shape={g:('nl_b2480_out(' in body(g),'for (;;)' in body(g),rem+'(' in body(g)) for g in f}
    assert shape[prn]==(True,True,False) and shape[clear]==(False,True,True) and shape[count]==(False,True,False) and shape[move]==(False,False,False),shape
    lt=re.search(r'\} (nl_type_\d+);\n',s[s.index('typedef struct { u'):]); node=re.search(r'typedef struct \{ nl_type_\d+ f0; nl_type_\d+ f1; uint32_t f2; \} (nl_type_\d+);',s).group(1)
    s=re.sub(r'int main\(void\)\n\{.*',"",s,flags=re.S)
    return s+f'''
#include <stdio.h>
uint32_t nl_b2480_in(void){{return 0;}} void nl_b2480_out(uint32_t v){{(void)v;}}
#define INIT uintptr_t h=(uintptr_t)calloc(1,sizeof({node})),t; {{ {node} e={{0}}; *({node}*)h=EMPTY; }} {ins}(h,0,0); t=(({node}*)h)->f0.some;
#define APPEND(k) {app}(t,k,0)
#define LAST (void*)(({node}*)t)->f1.some
#define REMOVE(p) {rem}(h,t,(uintptr_t)(p),0)
#define MOVE(p) {move}(t,(uintptr_t)(p),0)
#define COUNT(k) {count}(h,t,k,0)
#define CLEAR {clear}(h,t,0)
'''.replace('EMPTY','(%s){%s}'%(node,'.f2=0' if '.tag' not in s else '.f0={.tag=1},.f1={.tag=1}'))+DRV
e=open(bm).read()
VERS={'C版':ns['csrc'](0),'C・番人・直接':ns['CS']+ns['CDIRECT']+ns['CEND'],'写し（そのまま）':pank(e),'写し（リンク1語）':pank(niche(e))}
COLS=['メモリ B/個','走査（番地順）','外して解放＋足す','移すだけ','走査（乱れた後）','全解放']
OPS=2000000 if N<=1000 else 1000000
with tempfile.TemporaryDirectory() as d:
    X={}
    for i,(k,s) in enumerate(VERS.items()):
        p=f'{d}/{i}'; open(p+'.c','w').write(s); subprocess.run(['gcc-14','-std=gnu17','-O2','-w','-DNDEBUG',p+'.c','-o',p],check=True); X[k]=p
    R={k:[] for k in X}
    for r in range(REPS):
        ks=list(X); ks=ks[r%4:]+ks[:r%4]
        for k in ks: R[k].append([float(x) for x in subprocess.run(['taskset','-c',CPU,X[k],str(N),str(OPS)],capture_output=True,text=True,check=True).stdout.split()])
assert len({r[6] for v in R.values() for r in v})==1
rnd=random.Random(2480)
print(f'{N}個 CPU{CPU} {REPS}回\t'+'\t'.join(COLS))
for k,v in R.items(): print(k+'\t'+'\t'.join(f'{st.median(c):.2f}' for c in list(zip(*v))[:6]))
def ratios(k,base):
    o=[]
    for c in range(6):
        pr=[(a[c],b[c]) for a,b in zip(R[k],R[base])]; q=lambda z: st.median(x for x,_ in z)/st.median(y for _,y in z)
        bs=sorted(q(rnd.choices(pr,k=len(pr))) for _ in range(2000)); lo,hi=bs[50],bs[1949]
        o.append(f"{q(pr):.2f} [{lo:.2f}-{hi:.2f}] "+('以内' if hi<=1.2 else '超過' if lo>1.2 else '決まらない'))
    print(k+'\t'+'\t'.join(o))

print('C版に対する比（中央値、95%の幅）')
for k in list(R)[1:]: ratios(k,'C版')
print('同じ形のC（C・番人・直接）に対する比')
for k in list(R)[2:]: ratios(k,'C・番人・直接')
