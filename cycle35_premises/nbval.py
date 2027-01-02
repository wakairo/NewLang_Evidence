"""nbval.py NORMAL NOBODY LIST STRIDE OUT: the C of both, built with sanitizers and run: values of scalar functions, main, allocations, frees, assurance."""
import sys,subprocess,re,os,json,collections,tempfile,pathlib,shutil
from concurrent.futures import ThreadPoolExecutor
A,B,lst,k,out=sys.argv[1:]; I=[l.strip() for l in open(lst)][::int(k)]
T='usize|u8|u16|u32|u64|i32|i64|isize|bool'
SIG=re.compile(rf'(?m)^( *)(fn (\w+)\(((?:\s*\w+\s*:\s*(?:{T})\s*,?)*)\)\s*->\s*({T}|unit)\b)')
V={'bool':['0','1'],'u8':['0','1','7','255'],'u16':['0','3','65535'],'u32':['0','1','9','4294967295u'],'u64':['0','2','17','18446744073709551615ull'],'usize':['0','1','2','5','64','18446744073709551615ull'],'i32':['0','-1','8','2147483647','(-2147483647-1)'],'i64':['0','-3','11','9223372036854775807ll'],'isize':['0','-1','4','9223372036854775807ll']}
def sh(a,t=60,env=None):
    try: p=subprocess.run(a,capture_output=True,timeout=t,env=env)
    except subprocess.TimeoutExpired: return 'time',b'',b''
    return p.returncode,p.stdout,p.stderr
CC=['gcc','-std=gnu17','-O1','-w','-fsanitize=address,undefined','-fno-sanitize-recover=all','-include','/tmp/nbshim.h']
def go(exe,fail=None):
    e=dict(os.environ,ASAN_OPTIONS='detect_leaks=1'); 
    if fail is not None: e['FAILAT']=str(fail)
    r,o,s=sh([exe],20,e); L=[x for x in s.decode(errors='replace').split('\n') if x.startswith(('alloc','free'))]
    bad='Sanitizer' in s.decode(errors='replace') or b'runtime error' in s
    return r,o.decode(errors='replace'),L,bad
def one(f):
    r={'f':f}; d=tempfile.mkdtemp(dir='/tmp/nbv')
    try:
        a=sh([A,f]); b=sh([B,f])
        if a[0]==0 and b[0]==0:
            for n,x in(('a',a),('b',b)):
                open(f'{d}/{n}.c','wb').write(x[1])
                if sh([*CC,f'{d}/{n}.c','-o',f'{d}/{n}'])[0]: r['main']='build '+n; break
            else:
                x,y=go(d+'/a'),go(d+'/b'); r['main']='same' if x==y else 'DIFF'; r['bad']=[x[3],y[3]]; r['rc']=x[0]; r['allocs']=n=sum(l.startswith('alloc') for l in x[2])
                if x!=y: r['x'],r['y']=str(x)[:600],str(y)[:600]
                fl=[]
                for i in range(min(n,6)):
                    p,q=go(d+'/a',i),go(d+'/b',i); fl.append('same' if p==q else 'DIFF'); r['bad'][0]|=p[3]; r['bad'][1]|=q[3]
                    if p!=q: r['x'],r['y']=str(p)[:600],str(q)[:600]
                r['fails']=fl
        # values of the functions that take and give numbers
        t=pathlib.Path(f).read_text(errors='replace'); F=[]
        if 'extern(c)' not in t:
            def sub(m):
                if m[3]=='main': return m[0]
                ps=re.findall(rf':\s*({T})\b',m[4])
                F.append((m[3],ps,m[5])); return m[1]+'export(c) '+m[2]
            u=SIG.sub(sub,t)
            if F:
                open(d+'/u.nl','w').write(u); ra=sh([A,'--emit-c-library',d+'/la',d+'/u.nl']); rb=sh([B,'--emit-c-library',d+'/lb',d+'/u.nl']); r['lib']=[ra[0],rb[0]]
                if ra[0]==0 and rb[0]==0:
                    H=['#include <setjmp.h>','#include <signal.h>','#include <stdio.h>','#include <stdlib.h>','#include "LIB.h"','static sigjmp_buf j; static void h(int s){siglongjmp(j,1);}','int main(void){signal(SIGABRT,h);int n=0;'] ; calls=0
                    for name,ps,res in F:
                        args=[[]]
                        for p in ps: args=[x+[v] for x in args for v in V[p]]
                        if len(args)>60: args=args[::len(args)//60+1]
                        for z in args:
                            calls+=1; c=f'{name}({",".join(z)})'
                            H.append(f'if(!sigsetjmp(j,1))'+('{'+c+';puts("u");}' if res=='unit' else f'printf("%lld\\n",(long long){c});')+'else puts("A");')
                    H.append('return 0;}'); R=[]
                    for n in 'ab':
                        open(f'{d}/h{n}.c','w').write('\n'.join(H).replace('LIB',f'l{n}'))
                        if sh([*CC,'-I',d,f'{d}/h{n}.c',f'{d}/l{n}.c','-o',f'{d}/L{n}'])[0]: r['val']='build '+n; break
                        R.append(go(f'{d}/L{n}'))
                    else:
                        r['val']='same' if R[0]==R[1] else 'DIFF'; r['calls']=calls; r['funs']=len(F); r['vbad']=[R[0][3],R[1][3]]; r['aborts']=R[0][1].count('A\n'); r['vrc']=R[0][0]
                        if R[0]!=R[1]: r['x'],r['y']=str(R[0])[:600],str(R[1])[:600]
    finally: shutil.rmtree(d,ignore_errors=True)
    return r
C=collections.Counter()
with ThreadPoolExecutor(4) as E, open(out,'w') as o:
    for r in E.map(one,I):
        o.write(json.dumps(r)+'\n')
        for q in('main','lib','val','bad','vbad'):
            if q in r: C[q,str(r[q])]+=1
        for z in r.get('fails',[]): C['alloc failure',z]+=1
        C['calls']+=r.get('calls',0); C['functions']+=r.get('funs',0); C['aborts']+=r.get('aborts',0); C['programs with allocations']+=r.get('allocs',0)>0
for a,b in sorted(C.items(),key=str): print(a,b)
