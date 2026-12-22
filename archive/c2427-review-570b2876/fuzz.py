import random,subprocess,sys,os,itertools,collections
from concurrent.futures import ThreadPoolExecutor
CLOSE={'raw':'deallocate(allocation, raw);','typed':'let k = loan_exclusive_read(life) { |z| destroy(p, z) }; let fz = erase_slot<u8>(k); finalize_domain(life); deallocate(allocation, fz);'}
V=['x','y','i']                      # x,y: u8 ; i: usize
class G:
    def __init__(s,seed):
        s.r=random.Random(seed); s.heap=s.r.choice(['none','raw','typed']); s.bad=s.r.random()<.35; s.n=0
    def val(s,v): return ('c',s.r.randrange(0,4) if v=='i' and s.r.random()<.9 else s.r.randrange(0,9))
    def block(s,d,closed):
        """returns (stmts, closed_after, terminated)"""
        out=[]
        for _ in range(s.r.randrange(0,3)+ (d==0)):
            k=s.r.random()
            if k<.38:
                v=s.r.choice(V); out.append(('set',v,s.val(v)))
            elif k<.44: out.append(('copy','x','y'))
            elif k<.54 and s.heap=='typed' and not closed: out.append(('hset',s.r.randrange(9)))
            elif k<.60 and s.heap=='typed' and not closed: out.append(('hget',s.r.choice('xy')))
            elif k<.66: out.append(('idx',))
            elif k<.72: out.append(('wset',s.r.randrange(9)))
            elif d<3:
                form=s.r.choice(['if0','if1','val','bor','val3']); n={'val3':3}.get(form,2)
                toclose= s.heap!='none' and not closed and s.r.random()<.45
                arms=[];
                for a in range(n):
                    b,c,t=s.block(d+1,closed)
                    if not t and toclose and not c and not(s.bad and s.r.random()<.25): b.append(('close',)); c=True
                    if not t and s.r.random()<.2:
                        if s.heap!='none' and not c and not(s.bad and s.r.random()<.3): b.append(('close',)); c=True
                        b.append(('ret',s.r.choice(['x','y',5]))); t=True
                    arms.append((b,c,t))
                out.append((form,[a[0] for a in arms]))
                live=[a[1] for a in arms if not a[2]]
                if not live: return out,True,True
                closed=live[0] if not s.bad else s.r.choice(live)
        return out,closed,False
    def make(s):
        s.body,c,t=s.block(0,s.heap=='none')
        if not t:
            if not c and not(s.bad and s.r.random()<.2): s.body.append(('close',))
            s.body.append(('idx',)); s.body.append(('ret',s.r.choice('xy')))
        return s
def src(g):
    n=[0]
    def e(v,c): return f"{'usize' if v=='i' else 'u8'}({c[1]})"
    def B(b):
        o=[];term=False
        for q in b:
            n[0]+=1;m=n[0];k=q[0]
            if k=='set': o.append(f"let o{m} = loan_write({q[1]}) {{ |r{m}| replace(r{m}, {e(q[1],q[2])}) }};")
            elif k=='copy': o.append(f"let t{m} = y; let o{m} = loan_write(x) {{ |r{m}| replace(r{m}, t{m}) }};")
            elif k=='wset': o.append(f"let o{m} = replace(w, u8({q[1]}));")
            elif k=='hset': o.append(f"let o{m} = loan_read(life) {{ |s{m}| replace(ref_from_ptr(write, p, s{m}), u8({q[1]})) }};")
            elif k=='hget': o.append(f"let t{m} = loan_read(life) {{ |s{m}| read(ref_from_ptr(read, p, s{m})) }}; let o{m} = loan_write({q[1]}) {{ |r{m}| replace(r{m}, t{m}) }};")
            elif k=='idx': o.append(f"let t{m} = i; let o{m} = loan_read(xs) {{ |a{m}| read(element(array_span(a{m}), t{m})) }};")
            elif k=='close': o.append(CLOSE[g.heap])
            elif k=='ret': o.append(f"return {q[1] if isinstance(q[1],str) else 'u8(%d)'%q[1]};");term=True
            else:
                a=[B(z) for z in q[1]]
                if k[:2]=='if': o.append(f"if (c{k[2]}) {{ {a[0][0]} }} else {{ {a[1][0]} }};")
                elif k=='val': o.append(f"match s {{ A => {{ {a[0][0]} }}, B(_) => {{ {a[1][0]} }}, }};")
                elif k=='bor': o.append(f"match b {{ A => {{ {a[0][0]} }}, B(_) => {{ {a[1][0]} }}, }};")
                else: o.append(f"match u {{ C => {{ {a[0][0]} }}, D => {{ {a[1][0]} }}, E => {{ {a[2][0]} }}, }};")
                if all(z[1] for z in a): term=True; o[-1]=o[-1][:-1]
        return ' '.join(o)+('' if term else ' unit'),term
    body,_=B(g.body)
    pre="let x = u8(1); let y = u8(2); let i = usize(0); let xs = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; "
    if g.heap!='none':
        ty='' if g.heap=='raw' else "let ee = into_slot<u8>(raw); let life = lifetime_domain(); let p = loan_read(life) { |s| initialize(ee, u8(7), s) }; "
        body="match try_allocate_one<u8>() { None => { u8(200) }, Some(gg) => { let OneBacking { allocation, raw } = gg; "+ty+body+" }, }"
    f="sum S { A, B(u8) }\nsum U { C, D, E }\nfn f(c0: bool, c1: bool, s: S, b: ref<read,S>, u: U, w: ref<write,u8>) -> u8 { "+pre+body+" }\n"
    m=[]
    for j,(c0,c1,s,b,u) in enumerate(INP):
        r,w=run(g,(c0,c1,s,b,u))[:2]
        sm=lambda z:'S::A' if z==0 else 'S::B(u8(3))'
        m.append(f"let b{j} = {sm(b)}; let w{j} = u8(50); let r{j} = loan_read(b{j}) {{ |q| loan_write(w{j}) {{ |v| f({str(bool(c0)).lower()}, {str(bool(c1)).lower()}, {sm(s)}, q, U::{'CDE'[u]}, v) }} }}; assert(r{j} == u8({r})); assert(w{j} == u8({w}));")
    return f+"fn t"+"() -> unit { "+' '.join(m)+" unit }\nfn main() -> unit { t() }\n"
ALL=list(itertools.product((1,0),(1,0),(0,1),(0,1),(0,1,2)))
INP=[(1,1,0,0,0),(0,1,1,0,1),(1,0,0,1,2),(0,0,1,1,0),(1,1,1,1,1)]
def run(g,inp):
    st={'x':1,'y':2,'i':0,'w':50,'h':7,'live':g.heap!='none','bad':set()}
    c0,c1,s,b,u=inp
    def B(bl):
        for q in bl:
            k=q[0]
            if k=='set': st[q[1]]=q[2][1]
            elif k=='copy': st['x']=st['y']
            elif k=='wset': st['w']=q[1]
            elif k in('hset','hget','close') and not st['live']: st['bad'].add('uaf')
            elif k=='hset': st['h']=q[1]
            elif k=='hget': st[q[1]]=st['h']
            elif k=='close': st['live']=False
            elif k=='idx':
                if st['i']>3: st['bad'].add('oob')
            elif k=='ret':
                if st['live']: st['bad'].add('leak')
                return st[q[1]] if isinstance(q[1],str) else q[1]
            else:
                a={'if0':1-c0,'if1':1-c1,'val':s,'bor':b,'val3':u}[k]
                r=B(q[1][a])
                if r is not None: return r
        return None
    r=B(g.body); return r,st['w'],st['bad']
def one(a):
    seed,N,tag=a; g=G(seed).make(); bad=set()
    for z in ALL: bad|=run(g,z)[2]
    p=f"/tmp/ev/f/{tag}{seed}"; open(p+'.nl','w').write(src(g))
    q=subprocess.run([N,'--check',p+'.nl'],capture_output=True,text=True)
    if q.returncode:
        d=q.stderr+q.stdout; code=d[d.find('['):d.find(']')+1]; cat=d.split('error(')[1].split(')')[0] if 'error(' in d else 'CRASH%d'%q.returncode
        os.remove(p+'.nl'); return seed,'reject',bool(bad),cat+code
    if bad: return seed,'UNSOUND',sorted(bad),''
    q=subprocess.run([N,p+'.nl'],capture_output=True,text=True)
    if q.returncode: os.remove(p+'.nl'); return seed,'c17stop',False,(q.stderr)[-90:].strip()
    open(p+'.c','w').write(q.stdout)
    q=subprocess.run(['gcc','-std=c17','-Wall','-Wextra','-Werror','-pedantic','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all',p+'.c','-o',p],capture_output=True,text=True)
    if q.returncode: return seed,'CCFAIL',False,q.stderr[:200]
    q=subprocess.run([p],capture_output=True,text=True)
    if q.returncode: return seed,'WRONG',False,q.stderr[:200]
    for x in('.nl','.c',''): os.remove(p+x)
    return seed,'native',False,''
if __name__=='__main__':
    N,tag,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
    with ThreadPoolExecutor(4) as ex: R=list(ex.map(one,[(s,N,tag) for s in range(a,b)]))
    C=collections.Counter((r[1],r[2] if isinstance(r[2],bool) else 'bad') for r in R); print(tag,dict(C))
    print(' legal rejected:',collections.Counter(r[3] for r in R if r[1]=='reject' and not r[2]).most_common(8))
    print(' illegal rejected:',collections.Counter(r[3] for r in R if r[1]=='reject' and r[2]).most_common(8))
    print(' c17stop:',collections.Counter(r[3] for r in R if r[1]=='c17stop').most_common(4))
    for r in R:
        if r[1] in('UNSOUND','CCFAIL','WRONG') : print(r)
