"""Random functions over places that are lent whole or by field. A Python
evaluator says for which inputs the source goes out of range. An accepted
function must be in range for all of them, and its C must give the same."""
import random,subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
NL,seed,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
import tempfile; D=tempfile.mkdtemp()
HEAD='''struct P { x: u8, y: u8 }
struct Q { p: P, z: u8 }
struct R { v0: u8, v1: u8, v2: u8, v3: u8, v4: u8 }
sum S { Empty, One(P), Two(Q), Num(u8) }
struct T { d: LifetimeDomain, n: u8, q: P, f: bool }
fn set(r: ref<write,u8>, v: u8) -> unit { store(r, v) }
fn bump(r: ref<write,u8>) -> u8 { let v = read(r); if (v < u8(200)) { store(r, v + u8(3)); v } else { v } }
fn flip(r: ref<write,bool>) -> bool { let v = read(r); store(r, !v); v }
fn swp(a: ref<write,u8>, b: ref<write,u8>) -> unit { let t = read(a); store(a, read(b)); store(b, t) }
fn setp(r: ref<write,P>, v: u8) -> unit { store(r@y, v) }
fn sets(r: ref<write,S>, v: u8) -> unit { match r { Empty => { unit }, One(p) => { store(p@x, v) }, Two(q) => { store(q@z, v) }, Num(k) => { store(k, v) }, } }
fn gets(r: ref<read,S>) -> u8 { match r { Empty => { u8(0) }, One(p) => { read(p@x) }, Two(q) => { let i = q@p; read(i@y) }, Num(k) => { read(k) }, } }
'''
class Ov(Exception): pass
# state: a,b,c (u8), f,g (bool), o: None|[x,y], s: variant, t: [n,[x,y],f]
class G:
  def __init__(s,r): s.r=r; s.k=0
  def nm(s): s.k+=1; return f'v{s.k}'
  # expressions: (source, evaluator). places readable directly
  def u8(s,env,d=0):
    r=s.r; w=r.random()
    if w<.25: k=r.choice([0,1,2,5,50,100,200,250]); return f'u8({k})',lambda st:k
    if w<.6 or d>1:
      v=r.choice(env); return v,lambda st,v=v:st[v]
    a,ea=s.u8(env,d+1)
    k=r.choice([1,3,10,60]); 
    if r.random()<.5:
      def e(st):
        z=ea(st)+k
        if z>255: raise Ov
        return z
      return '{ '+a+f' + u8({k}) }}',e
    def e(st):
      z=ea(st)-k
      if z<0: raise Ov
      return z
    return '{ '+a+f' - u8({k}) }}',e
  def cond(s,env,be):
    r=s.r; w=r.random()
    if w<.35 and be:
      v=r.choice(be); return (v,lambda st:st[v]) if r.random()<.6 else ('!'+v,lambda st:not st[v])
    v=r.choice(env);k=r.choice([1,5,50,100,195,200,245]);op=r.choice(['<','>'])
    return f'{v} {op} u8({k})',(lambda st:st[v]<k) if op=='<' else (lambda st:st[v]>k)
  def let(s,env,be):
    """read something into a fresh local"""
    r=s.r;n=s.nm();w=r.choice(['ty','tn','tqy','tln','tlq','oy','sz','tf','cmp','lf'])
    env2,be2=env,be
    if w in('tn','ty'): src,ev='t@n',lambda st:st['t'][0]
    elif w=='tqy': m=s.nm(); 
    if w=='tqy': return f'let {m} = t@q; let {n} = {m}@y;',lambda st:st.__setitem__(n,st['t'][1][1]),env+[n],be
    if w=='tln': src,ev='loan_read(t@n) { |r| read(r) }',lambda st:st['t'][0]
    if w=='tlq': src,ev='loan_read(t) { |r| let q = r@q; read(q@x) }',lambda st:st['t'][1][0]
    if w=='oy': src,ev='loan_read(o) { |r| match r { None => { u8(7) }, Some(p) => { read(p@y) }, } }',lambda st:7 if st['o'] is None else st['o'][1]
    if w=='sz': src,ev='loan_read(s) { |r| gets(r) }',gets
    if w in('tf','cmp','lf'):
      if w=='tf': src,ev='t@f',lambda st:st['t'][2]
      elif w=='lf':
        v=r.choice(be); src,ev=f'loan_read({v}) {{ |r| read(r) }}',lambda st:st[v]
      else:
        src,ev=s.cond(env,be)
      return f'let {n} = {src};',lambda st:st.__setitem__(n,ev(st)),env,be+[n]
    return f'let {n} = {src};',lambda st:st.__setitem__(n,ev(st)),env+[n],be
  def stmt(s,env,be,d):
    r=s.r;w=r.choice(['a','a','f','f','tn','t','tq','tf','o','o','o2','s','s2','s3','if','if','loop','mt'])
    x,ex=s.u8(env)
    if w in('if','loop','mt') and d>1: w='a'
    if w=='a':
      v=r.choice([e for e in env])
      m=r.randrange(4)
      if m==0: return f'loan_write({v}) {{ |r| store(r, {x}) }};',lambda st:st.__setitem__(v,ex(st))
      if m==1: return f'loan_write({v}) {{ |r| set(r, {x}) }};',lambda st:st.__setitem__(v,ex(st))
      if m==2:
        def e(st):
          if st[v]<200: st[v]+=3
        z=s.nm(); return f'let {z} = loan_write({v}) {{ |r| bump(r) }};',e
      u=r.choice(env)
      if u==v: return 'unit;',lambda st:None
      def e(st): st[u],st[v]=st[v],st[u]
      return f'loan_write({v}) {{ |r| loan_write({u}) {{ |q| {r.choice(["swp","swap"])}(r, q) }} }};',e
    if w=='f':
      v=r.choice(be); c,ec=s.cond(env,be); m=r.randrange(3)
      if m==0: return f'loan_write({v}) {{ |r| store(r, {c}) }};',lambda st:st.__setitem__(v,ec(st))
      if m==1: z=s.nm(); return f'let {z} = loan_write({v}) {{ |r| flip(r) }};',lambda st:st.__setitem__(v,not st[v])
      z=s.nm(); return f'let {z} = loan_write({v}) {{ |r| replace(r, true) }};',lambda st:st.__setitem__(v,True)
    if w=='tn': 
      def e(st): st['t'][0]=ex(st)
      return r.choice([f'loan_write(t@n) {{ |r| store(r, {x}) }};',f'loan_write(t) {{ |r| store(r@n, {x}) }};',f'loan_write(t@n) {{ |r| set(r, {x}) }};']),e
    if w in('t','tq'):
      def e(st): st['t'][1][1]=ex(st)
      return r.choice([f'loan_write(t@q) {{ |r| store(r@y, {x}) }};',f'loan_write(t) {{ |r| let q = r@q; store(q@y, {x}) }};',f'loan_write(t@q) {{ |r| setp(r, {x}) }};']),e
    if w=='tf':
      c,ec=s.cond(env,be)
      def e(st): st['t'][2]=ec(st)
      return f'loan_write(t@f) {{ |r| store(r, {c}) }};',e
    if w=='o':
      def e(st):
        if st['o'] is not None: st['o'][1]=ex(st)
      b=r.choice([f'store(p@y, {x})',f'setp(p, {x})',f'set(p@y, {x})'])
      return f'loan_write(o) {{ |r| match r {{ None => {{ unit }}, Some(p) => {{ {b} }}, }} }};',e
    if w=='o2':
      if r.random()<.4: return 'loan_write(o) { |r| store(r, Option<P>::None) };',lambda st:st.__setitem__('o',None)
      y,ey=s.u8(env)
      def e(st): st['o']=[ex(st),ey(st)]
      return f'loan_write(o) {{ |r| store(r, Option<P>::Some(P {{ x: {x}, y: {y} }})) }};',e
    if w=='s':
      def e(st): sets(st,ex(st))
      return f'loan_write(s) {{ |r| sets(r, {x}) }};',e
    if w=='s2':
      def e(st):
        v=st['s']
        if v[0]==1: a=v[1]; a[0],a[1]=a[1],a[0]
        if v[0]==2: v[1][0]=ex(st); v[2]=v[1][0]
      return f'loan_write(s) {{ |r| match r {{ Empty => {{ unit }}, One(p) => {{ swp(p@x, p@y) }}, Two(q) => {{ let i = q@p; store(i@x, {x}); store(q@z, read(i@x)) }}, Num(k) => {{ unit }}, }} }};',e
    if w=='s3':
      m=r.randrange(4); y,ey=s.u8(env)
      def e(st): st['s']=[[0],[1,[ex(st),ey(st)]] if m==1 else 0,[2,[ex(st),ey(st)],ex(st)] if m==2 else 0,[3,ex(st)] if m==3 else 0][m]
      c=['S::Empty',f'S::One(P {{ x: {x}, y: {y} }})',f'S::Two(Q {{ p: P {{ x: {x}, y: {y} }}, z: {x} }})',f'S::Num({x})'][m]
      return f'loan_write(s) {{ |r| store(r, {c}) }};',e
    if w=='if':
      c,ec=s.cond(env,be); a,ea=s.block(env,be,d+1); b,eb=s.block(env,be,d+1)
      return f'if ({c}) {{ {a} unit }} else {{ {b} unit }};',lambda st:(ea if ec(st) else eb)(dict_view(st))
    if w=='mt':
      n=s.nm(); a,ea=s.block(env+[n],be,d+1); b,eb=s.block(env,be,d+1)
      def e(st):
        if st['o'] is None: eb(st)
        else: st[n]=st['o'][1]; ea(st)
      z=s.nm()
      return f'let {z} = loan_read(o) {{ |r| match r {{ None => {{ Option<u8>::None }}, Some(p) => {{ Option<u8>::Some(read(p@y)) }}, }} }}; match {z} {{ None => {{ {b} unit }}, Some({n}) => {{ {a} unit }}, }};',e
    n=s.nm(); a,ea=s.block(env+[n],be,d+1)
    k=r.choice([1,2,3])
    z=s.nm()
    def e(st):
      for i in range(k): st[n]=i; ea(st)
    # the loop parameter itself can be lent; carry a counter of its own
    j=s.nm()
    return f'let {z} = loop ({j} = u8(0)) {{ if ({j} < u8({k})) {{ let {n} = {j}; {a} continue({j} + u8(1)); }} else {{ break {j}; }} }};',e
  def block(s,env,be,d):
    out=[];ev=[]
    for _ in range(s.r.randint(1,4 if d else 7)):
      if s.r.random()<.35: t,e,env,be=s.let(env,be)
      else: t,e=s.stmt(env,be,d)
      out.append(t);ev.append(e)
    def run(st):
      for e in ev: e(st)
    s.env,s.be=env,be
    return ' '.join(out),run
def dict_view(st): return st
def gets(st):
  v=st['s']; return [lambda:0,lambda:v[1][0],lambda:v[1][1],lambda:v[1]][v[0]]()
def sets(st,x):
  v=st['s']
  if v[0]==1: v[1][0]=x
  if v[0]==2: v[2]=x
  if v[0]==3: v[1]=x
INP=[(a,b,f) for a in (0,1,5,50,99,195,200,246,255) for b in (0,3,100,255) for f in (False,True)]
def one(i):
  r=random.Random(seed*1000003+i); g=G(r)
  body,run=g.block(['a','b'],['f','h'],0); env=g.env
  ret=r.choice(env)
  sv=r.randrange(4); on=r.random()<.7
  s0=['S::Empty','S::One(P { x: a, y: b })','S::Two(Q { p: P { x: b, y: a }, z: u8(4) })','S::Num(a)'][sv]
  src=HEAD+'fn w(a: u8, b: u8, f: bool) -> R { let h = a < b; let o = '+('Option<P>::Some(P { x: a, y: b })' if on else 'Option<P>::None')+f'; let s = {s0}; let t = T {{ d: lifetime_domain(), n: a, q: P {{ x: u8(1), y: b }}, f: f }}; '+body+f' let w1 = t@n; let w2 = loan_read(s) {{ |r| gets(r) }}; let w3 = loan_read(o) {{ |r| match r {{ None => {{ u8(0) }}, Some(p) => {{ read(p@y) }}, }} }}; let w4 = t@q; let w5 = w4@y; let T {{ d: d, n: tn, q: tq, f: tf }} = t; finalize_domain(d); R {{ v0: {ret}, v1: w1, v2: w2, v3: w3, v4: w5 }} }}\n'
  ok=True;res=[]
  for a,b,f in INP:
    st=dict(a=a,b=b,f=f,h=a<b,o=[a,b] if on else None,s=[[0],[1,[a,b]],[2,[b,a],4],[3,a]][sv],t=[a,[1,b],f])
    try: run(st)
    except Ov: ok=False; break
    e=[st[ret],st['t'][0],gets(st),0 if st['o'] is None else st['o'][1],st['t'][1][1]]
    res.append(((a,b,f),e))
  main='fn main() -> unit { '
  if ok:
    for (a,b,f),e in res[::7]:
      n=g.nm(); main+=f'let {n} = w(u8({a}), u8({b}), {str(f).lower()}); '
      for j in range(5): m=g.nm(); main+=f'let {m} = {n}@v{j}; assert({m} == u8({e[j]})); '
  main+='unit }\n'
  p=f'{D}/{i}.nl'; open(p,'w').write(src+main)
  try: q=subprocess.run([NL,p],capture_output=True,timeout=120)
  except subprocess.TimeoutExpired: return i,'TIMEOUT'
  if q.returncode:
    d=q.stderr.decode()
    if not d.count('error('): return i,'NOC' if 'spine' in d else 'CRASH '+d[-200:]
    k=d.split('[')[1].split(']')[0]
    if 'internal' in d.split('[')[0]: return i,'INTERNAL'
    os.remove(p)
    return i,('refused-right ' if ok else 'refused-wrong ')+k
  if not ok: return i,'FALSE-ACCEPT'
  c=p[:-3]+'.c'; open(c,'wb').write(q.stdout)
  z=subprocess.run(['gcc','-std=c17','-O1','-Wall','-Wextra','-Werror','-fsanitize=address,undefined','-fno-sanitize-recover=all',c,'-o',p[:-3]],capture_output=True)
  if z.returncode: return i,'BADC '+z.stderr.decode()[:200]
  z=subprocess.run([p[:-3]],capture_output=True)
  if z.returncode: return i,'WRONG-RUN'
  for f in (p,c,p[:-3]): os.remove(f)
  return i,'ok'
XOR=True
import collections
C=collections.Counter()
with ThreadPoolExecutor(4) as e:
  for i,r in e.map(one,range(n)):
    C[r.split(' ')[0] if r.startswith(('BADC','CRASH')) else r]+=1
    if r.startswith(('FALSE','BADC','WRONG','CRASH','NOC','INTERNAL','TIMEOUT')): print(i,r,flush=True)
for k,v in C.most_common(): print(v,k)
