# Random expressions, written with only the braces that Pank asks for:
# the value is C's, and the verdict is that of the fully braced text.
import random,subprocess,sys,tempfile,os,re,collections
from multiprocessing import Pool
B='/home/user/w/d18/b/newlangc'
P={'||':1,'&&':2,'==':3,'!=':3,'<':3,'>':3,'<=':3,'>=':3,'+':6,'-':6,'*':7,'/':7,'%':7,'<<':8,'>>':8}
CP=dict(P,**{'==':3,'!=':3,'<':4,'>':4,'<=':4,'>=':4,'<<':5,'>>':5})
def num(r,d,t):
    if d==0 or r.random()<.2:
        return ('v',r.choice({'usize':'abc','m32':'xyz','u32':'uvw'}[t])) if r.random()<.7 else ('n',t,r.randint(1,9))
    if t=='usize':
        o=r.choice('+++*-/%'); return (o,num(r,d-1,t),('n',t,r.randint(1,9)) if o in '/%' and r.random()<.7 else num(r,d-1,t))
    if t=='m32': return (r.choice('+-*'),num(r,d-1,t),num(r,d-1,t))
    if r.random()<.5: return ('>>' if r.random()<.6 else '<<',num(r,d-1,t),('n','usize',r.randint(0,3)))
    return (r.choice(['+','/','%']),num(r,d-1,t),('n',t,r.randint(1,9)))
def boo(r,d):
    if d==0 or r.random()<.4:
        t=r.choice(['usize','m32','m32','u32']); o=['==','!=','<','>','<=','>='] if t!='m32' else ['==','==']
        return (r.choice(o),num(r,2,t),num(r,2,t)) if r.random()<.85 else ('v',r.choice('pq'))
    if r.random()<.35: return ('!',boo(r,d-1))
    return (r.choice(['&&','||']),boo(r,d-1),boo(r,d-1))
def paren(p,x,i,o):      # what Pank needs
    if x[0] not in P: return False
    a,b=P[o],P[x[0]]
    if a==3 and b==3: return True
    if a==8 and b==8: return True
    if (a==8)!=(b==8) and a>=6 and b>=6: return True
    return b<a or (b==a and i and o not in('&&','||'))
def pank(e,full):
    if e[0]=='v': return e[1]
    if e[0]=='n': return f'{e[1]}({e[2]})'
    if e[0]=='!':
        q=pank(e[1],full); return '!'+('{ %s }'%q if e[1][0] in P or (full and e[1][0]=='!') else q)
    s=[pank(x,full) for x in e[1:]]
    s=[('{ %s }'%q if (x[0] in P or x[0]=='!' if full else paren(P,x,i,e[0])) else q) for i,(x,q) in enumerate(zip(e[1:],s))]
    return f'{s[0]} {e[0]} {s[1]}'
def cc(e):
    if e[0]=='v': return e[1]
    if e[0]=='n': return '((%s)%d)'%({'usize':'size_t'}.get(e[1],'uint32_t'),e[2])
    if e[0]=='!': return f'(!{cc(e[1])})'
    return f'({cc(e[1])} {e[0]} {cc(e[2])})'
S='a: usize, b: usize, c: usize, x: m32, y: m32, z: m32, u: u32, v: u32, w: u32, p: bool, q: bool'
G='if (a < usize(10) && b < usize(10) && c < usize(10) && u < u32(100) && v < u32(100) && w < u32(100)) { %s } else { false }'
def src(e,full): return 'export(c) fn f(%s) -> bool { %s }\n'%(S,G%pank(e,full))
def code(t): 
    g=re.findall(r'\[([A-Z0-9-]+)\]',t); return g[0] if g else 'ok'
def go(seed):
    r=random.Random(seed); e=boo(r,2); d=tempfile.mkdtemp(dir='/tmp')
    try:
        k=[]
        for full in(0,1):
            open(d+'/x.nl','w').write(src(e,full))
            k.append(subprocess.run([B,'--check',d+'/x.nl'],capture_output=True,text=True).stderr)
        if code(k[0])!=code(k[1]): return 'VERDICT',code(k[0]),code(k[1]),pank(e,0)
        if code(k[0])!='ok': return 'refused',code(k[0]),pank(e,0)
        open(d+'/x.nl','w').write(src(e,0))
        m=subprocess.run([B,'--emit-c-library',d+'/o',d+'/x.nl'],capture_output=True,text=True)
        if m.returncode: return 'NOEMIT',code(m.stderr),pank(e,0)
        open(d+'/m.c','w').write('#include "o.h"\n#include <stdio.h>\n#include <stdint.h>\n#include <stddef.h>\n#include <stdlib.h>\nint main(void){srand(1);for(int i=0;i<4000;i++){size_t a=rand()%10,b=rand()%10,c=rand()%10;uint32_t x=rand()%5,y=rand()%5,z=rand()%5,u=rand()%100,v=rand()%100,w=rand()%100;if(i%2)x*=1u<<30,y=-y;_Bool p=rand()&1,q=rand()&1;if(f(a,b,c,x,y,z,u,v,w,p,q)!=(_Bool)('+cc(e)+'))return 1;}return 0;}')
        g=subprocess.run(['gcc-14','-std=gnu17','-w','-I'+d,d+'/m.c',d+'/o.c','-o',d+'/m'],capture_output=True,text=True)
        if g.returncode: return 'CC',g.stderr[:300],pank(e,0)
        return ('ok' if subprocess.run([d+'/m']).returncode==0 else 'WRONG'),'',pank(e,0)
    finally: subprocess.run(['rm','-rf',d])
if __name__=='__main__':
    with Pool(4) as Q: R=Q.map(go,range(int(sys.argv[1])),20)
    print(collections.Counter(x[0] for x in R)); print(collections.Counter(x[1] for x in R if x[0]=='refused'))
    ok=[x for x in R if x[0]=='ok']; print('operators in accepted',sum(len(re.findall(r'[<>=!]=|<<|>>|&&|\|\||[-+*/%<>]',x[2])) for x in ok)/max(1,len(ok)))
    for x in [x for x in R if x[0] not in('ok','refused')][:8]+ok[:4]: print(x)
