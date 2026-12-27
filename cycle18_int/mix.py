# Random programs that need the new conditions for their proofs: an accepted one
# must not break an obligation for any tried input, and no input may enter an
# arm that the note calls unentered. python3 mix.py NEWLANGC START END
import random,subprocess,sys,re,collections,itertools,tempfile,os
from multiprocessing import Pool
V={'u8':[0,1,2,3,5,7,16,100,127,128,200,253,254,255],'i8':[-128,-127,-100,-5,-2,-1,0,1,2,3,5,100,126,127]}
R={'u8':(0,255),'i8':(-128,127)}
class Bad(Exception): pass
class Stop(Exception): pass
def lit(t,n): return ('n',t,n)
def num(r,t,d):
    if d==0 or r.random()<.35: return ('v',r.choice('abc')) if r.random()<.7 else lit(t,r.choice([0,1,2,3,5,100] if r.random()<.6 else [abs(x) for x in V[t] if abs(x)<=R[t][1]]))
    return (r.choice('++--*/%'),num(r,t,d-1),num(r,t,d-1))
def cond(r,t,d):
    if d==0 or r.random()<.4: return (r.choice(['<','<=','>','>=','==','!=']),num(r,t,0),num(r,t,0 if r.random()<.6 else 1))
    x=r.random()
    if x<.4: return ('!',cond(r,t,d-1))
    return (r.choice(['&&','||']),cond(r,t,d-1),cond(r,t,d-1))
RK={'||':1,'&&':2,'==':3,'!=':3,'<':3,'>':3,'<=':3,'>=':3,'+':4,'-':4,'*':5,'/':5,'%':5}
def tx(e):
    if e[0]=='v': return e[1]
    if e[0]=='n': return f'{e[1]}({e[2]})'
    if e[0]=='!': q=tx(e[1]); return '!{ %s }'%q if e[1][0] in RK else '!'+q
    def s(x,right):
        q=tx(x)
        return '{ %s }'%q if x[0] in RK and (RK[x[0]]<RK[e[0]] or (RK[x[0]]==RK[e[0]] and (right and RK[e[0]]>2 or RK[e[0]]==3))) else q
    return f'{s(e[1],0)} {e[0]} {s(e[2],1)}'
def ev(e,env,t):
    v=ev0(e,env,t)
    if LINE is not None and type(v) is bool: SEEN.add((LINE,tx(e),v))
    return v
LINE=None;SEEN=set()
def ev0(e,env,t):
    k=e[0]
    if k=='v': return env[e[1]]
    if k=='n': return e[2]
    if k=='!': return not ev(e[1],env,t)
    if k=='&&': return ev(e[1],env,t) and ev(e[2],env,t)
    if k=='||': return ev(e[1],env,t) or ev(e[2],env,t)
    a,b=ev(e[1],env,t),ev(e[2],env,t)
    if k in RK and RK[k]==3: return {'<':a<b,'>':a>b,'<=':a<=b,'>=':a>=b,'==':a==b,'!=':a!=b}[k]
    if k in '/%':
        if b==0: raise Bad(k)
        if a==R[t][0]<0 and b==-1:
            if k=='/': raise Bad(k)
            return 0
        q=abs(a)//abs(b)*(1 if (a<0)==(b<0) else -1); return q if k=='/' else a-q*b
    v=a+b if k=='+' else a-b if k=='-' else a*b
    if not R[t][0]<=v<=R[t][1]: raise Bad(k)
    return v
def body(r,t,d):
    if d==0: return ('ret',num(r,t,1))
    x=r.random()
    if x<.25: return ('assert',cond(r,t,1),body(r,t,d-1))
    return ('if',cond(r,t,2),body(r,t,d-1),body(r,t,d-1 if r.random()<.5 else 0))
def out(s,L,ind):
    if s[0]=='ret': L.append(ind+tx(s[1])); return ('ret',s[1],len(L))
    if s[0]=='assert':
        L.append(ind+f'assert({tx(s[1])});'); n=len(L); return ('assert',s[1],out(s[2],L,ind),n)
    L.append(ind+f'if ({tx(s[1])}) {{'); n=len(L); a=out(s[2],L,ind+' '); L.append(ind+'} else {'); b=out(s[3],L,ind+' '); L.append(ind+'}'); return ('if',s[1],a,b,n)
def ex(s,env,t,seen):
    global LINE
    while 1:
        if s[0]=='ret': LINE=None; return ev(s[1],env,t)
        if s[0]=='assert':
            LINE=s[3]
            if not ev(s[1],env,t): raise Stop
            s=s[2]
        else:
            LINE=s[4]; s=s[2] if ev(s[1],env,t) else s[3]
def go(seed):
    r=random.Random(seed); t=r.choice(['u8','i8']); L=[f'fn f(a: {t}, b: {t}, c: {t}) -> {t} {{']; s=out(body(r,t,r.randint(1,3)),L,' '); L.append('}')
    src='\n'.join(L)+'\n'; fd,p=tempfile.mkstemp(suffix='.nl'); os.write(fd,src.encode()); os.close(fd)
    try: q=subprocess.run([sys.argv[1],'--check',p],capture_output=True,text=True,timeout=60)
    except subprocess.TimeoutExpired: return 'TIME',seed,src
    finally: os.unlink(p)
    if q.returncode not in(0,3): return 'CRASH',seed,src+q.stderr
    if q.returncode: return 'refused '+(re.findall(r'\[([A-Z0-9-]+)\]',q.stderr) or ['?'])[0],seed,src
    dead={(int(l),L[int(l)-1][int(x)-1:int(y)-1],w=='true') for l,x,y,w in re.findall(r':(\d+):(\d+)-\d+:(\d+): note\[UNENTERED-ARM\]: this is never (true|false)',q.stderr)}; SEEN.clear(); seen=SEEN
    if len(dead)==0 and 'UNENTERED' in q.stderr: return 'NOTE?',seed,src+q.stderr
    for a,b,c in itertools.product(V[t],repeat=3):
        try: ex(s,dict(a=a,b=b,c=c),t,seen)
        except Stop: pass
        except Bad as e: return 'FALSE ACCEPT',seed,src+f'{a} {b} {c} {e}'
    if dead&seen: return 'ENTERED',seed,src+q.stderr
    return 'ok'+(' with a dead arm' if dead else ''),seed,src
if __name__=='__main__':
    with Pool(3) as P: A=P.map(go,range(int(sys.argv[2]),int(sys.argv[3])),50)
    print(collections.Counter(x[0] for x in A).most_common(16))
    for x in [x for x in A if x[0].isupper()][:4]: print(*x,sep='\n')
