"""Choices that end where their nodes are released, and ones that do not. usage: pairs.py COMPILER [N,N..]"""
import runpy,subprocess,sys,re,time,os
from pathlib import Path
L=runpy.run_path('/home/user/p2476/tests/p2475/limits.py');end=L['end'];SET=L['SET']
def nxt(k):return f"{{ let target = loan_read(life) {{ |stable| next(p0, stable) }}; match target {{ None => {{ unit }}, Some(node) => {{ let seen = loan_read(life) {{ |stable| key(node, stable) }}; unit }}, }}; }};\n"
clear=lambda k:f"loan_read(life) {{ |stable| link(p0, Option<ptr<Node>>::None, stable) }};\n"
use=lambda k,s:f"loan_read(life) {{ |stable| {s} }};\n"
flag="let f%d = chance();\n"
VAL="""fn pick(on: bool, a: ptr<Node>, b: ptr<Node>) -> ptr<Node> { if (on) { a } else { b } }
"""
# each round k uses its own node(s) and flag; free(k) ends the node of the round
JOIN="""fn join(on: bool, a: ptr<Node>, b: ptr<Node>, stable: ref<read,LifetimeDomain>) -> unit { if (on) { link(a, Option<ptr<Node>>::Some(b), stable); link(b, Option<ptr<Node>>::Some(a), stable) } else { unit } }
fn part(b: ptr<Node>, stable: ref<read,LifetimeDomain>) -> unit { match next(b, stable) { None => { unit }, Some(a) => { link(a, Option<ptr<Node>>::None, stable); link(b, Option<ptr<Node>>::None, stable) }, } }
fn half(b: ptr<Node>, stable: ref<read,LifetimeDomain>) -> unit { match next(b, stable) { None => { unit }, Some(a) => { link(b, Option<ptr<Node>>::None, stable) }, } }
fn mark(on: bool, a: ptr<Node>, b: ptr<Node>, stable: ref<read,LifetimeDomain>) -> unit { if (on) { link(a, Option<ptr<Node>>::Some(b), stable) } else { unit } }
"""
J=lambda k:use(k,f"join(f{k}, p0, p{k}, stable)")
JF=lambda k:f"if (f{k}) {{ loan_read(life) {{ |stable| link(p0, Option<ptr<Node>>::Some(p{k}), stable) }}; loan_read(life) {{ |stable| link(p{k}, Option<ptr<Node>>::Some(p0), stable) }} }} else {{ unit }};\n"
PART=lambda k:use(k,f"part(p{k}, stable)")
def rounds(n,step):return ''.join(flag%k+step(k) for k in range(1,n+1))
S={

 'GOOD joined both ways, parted, node released':(1,lambda k:J(k)+PART(k)+end(k),nxt(0)),
 'GOOD the same, chosen by if in the body':(1,lambda k:JF(k)+PART(k)+end(k),nxt(0)),
 'BAD parted on one side only, node released':(1,lambda k:J(k)+use(k,f"half(p{k}, stable)")+end(k),nxt(0)),
 'BAD the last round parts one side only':(1,None,nxt(0)),
 'BAD the last round releases before it parts':(1,None,nxt(0)),
 'BAD parted from p0, but an older node still points at the released one':(2,None,None),
 'GOOD an older node pointed at it and was cleared':(2,None,None),
 # good: after the release the link is gone in both worlds
 'good link, cleared, node released':(1,lambda k:use(k,f"set(f{k}, p0, p{k}, stable)")+clear(k)+end(k),''),
 'good link, cleared before use, node released':(1,lambda k:use(k,f"set(f{k}, p0, p{k}, stable)")+nxt(k)+clear(k)+end(k),nxt(0)),
 'good link overwritten to a kept node':(1,lambda k:use(k,f"set(f{k}, p0, p{k}, stable)")+f"loan_read(life) {{ |stable| link(p0, Option<ptr<Node>>::Some(p0), stable) }};\n"+end(k),nxt(0)),
 # bad: the node is released while p0 may still point at it
 'bad link kept, node released, followed':(1,lambda k:use(k,f"set(f{k}, p0, p{k}, stable)")+end(k),nxt(0)),
 # bad: the last round only keeps it
 'bad only the last round keeps the link':(1,lambda k,n=None:None,nxt(0)),
 # bad: link is cleared on one path only
 'bad cleared only when the flag is set the other way':(1,lambda k:use(k,f"set(f{k}, p0, p{k}, stable)")+f"if (f{k}) {{ unit }} else {{ loan_read(life) {{ |stable| link(p0, Option<ptr<Node>>::None, stable) }} }};\n"+end(k),nxt(0)),
 # correlation with a node that stays (q): one of two links, the released one is not the one pointed at on the other path
 'bad points at a released or a kept node':(1,lambda k:use(k,f"link(p0, Option<ptr<Node>>::Some(pick(f{k}, p{k}, p0)), stable)")+end(k),nxt(0)),
 # an alias in a name outlives the release
 'bad alias in a name outlives the release':(1,lambda k:f"let q{k} = pick(f{k}, p{k}, p0);\n"+end(k)+f"let z{k} = loan_read(life) {{ |stable| key(q{k}, stable) }};\n",''),
 'good alias in a name used before the release':(1,lambda k:f"let q{k} = pick(f{k}, p{k}, p0);\n"+f"let z{k} = loan_read(life) {{ |stable| key(q{k}, stable) }};\n"+end(k),''),
}
def text(name,n):
    return swap(text_(name.replace(' (other way)',''),n)) if name.endswith('(other way)') else text_(name,n)
def swap(t):
    import re
    for f in ('join','mark'):
        t,c=re.subn(r'(fn %s\([^\n]*-> unit \{ if \(on\) )\{ ([^\n]*) \} else \{ unit \} \}\n'%f,r'\1{ unit } else { \2 } }\n',t);assert c==1
    return t
def text_(name,n):
    _,step,after=S[name]
    m=n+1
    g=lambda k:J(k)+PART(k)+end(k)
    if 'last round parts' in name: step=lambda k:g(k) if k<n else J(k)+use(k,f"half(p{k}, stable)")+end(k)
    if 'last round releases' in name: step=lambda k:g(k) if k<n else J(k)+end(k)+PART(0)
    if 'older node' in name:
        m=n+2;o=n+1;bad=name.startswith('BAD')
        step=lambda k:J(k)+use(k,f"mark(f{k}, p{o}, p{k}, stable)")+PART(k)+('' if bad else f"loan_read(life) {{ |stable| link(p{o}, Option<ptr<Node>>::None, stable) }};\n")+end(k)
        after=nxt(0).replace('p0','p%d'%o)
    if name=='bad only the last round keeps the link':
        g=S['good link, cleared, node released'][1]
        step=lambda k:g(k) if k<n else use(k,f"set(f{k}, p0, p{k}, stable)")+end(k)
    t=L['program'](m,SET+VAL+JOIN,'\0','')
    pre,post=t.split('\0');
    for k in range(1,n+1):
        assert end(k) in post;post=post.replace(end(k),'')
    return pre.replace('let pick = chance();\n','')+rounds(n,step)+after+post
if __name__=='__main__':
    B=sys.argv[1]
    names=[n+x for n in S for x in ('',' (other way)') if not x or n[0] in 'GB']
    for name in names if len(sys.argv)<4 else [n for n in names if re.search(sys.argv[3],n)]:
        print('##',name)
        for n in map(int,(sys.argv[2] if len(sys.argv)>2 else '1,2,4,8').split(',')):
            f=f'/tmp/w/pair_{os.getpid()}.nl';open(f,'w').write(text(name,n));o=[]
            for mode in ('0','1','2'):
                t=time.perf_counter()
                try:p=subprocess.run([B,f],capture_output=True,text=True,timeout=40,env=dict(os.environ,NLPROTO=mode,NLSTAT='1'))
                except subprocess.TimeoutExpired:o.append('over 20 s');continue
                t=time.perf_counter()-t;st=re.findall(r'walks=(\d+) trials=(\d+) closed=(\d+) rounds=(\d+)',p.stderr)
                o.append(f"{p.returncode} {(re.findall(r'\[([A-Z][A-Z0-9-]+)\]:',p.stderr) or ['ok'])[0]} {t*1000:.0f}ms {'/'.join(st[-1]) if st else ''}")
            os.remove(f);print(n,' | '.join(o),flush=True)
