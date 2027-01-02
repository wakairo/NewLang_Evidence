"""Random functions with 2-4 refs that can meet, or a ref to a sum. The answer
of each program is known by running it here. good: last addition just fits.
bad: one more. usage: overlap_rand.py SEED N MAIN NOBODY"""
import random,sys,subprocess,os,collections
H='struct S { a: u8, b: u8 }\nsum T { A(u8), B, C(u8) }\n'
def gen(r):
    n=r.choice([2,2,3,3,4]); kinds=[r.choice(['u','u','u','S']) for _ in range(n)]
    if r.random()<.35: kinds[r.randrange(n)]='T'
    ps=[f'p{i}' for i in range(n)]
    acc=['write' if r.random()<.75 else 'read' for _ in ps]
    # locals: s (S), x,y (u8), t (T)
    env={'s.a':r.randrange(9),'s.b':r.randrange(9),'x':r.randrange(9),'y':r.randrange(9),'t':r.choice([('A',3),('B',0),('C',4)])}
    args=[];loc=[]
    for k in kinds:
        if k=='S': args.append('s')
        elif k=='T': args.append('t')
        else: args.append(r.choice(['s.a','s.b','x','x','y']))
    def places(i): return [args[i]] if kinds[i]=='u' else ['s.a','s.b'] if kinds[i]=='S' else ['t']
    def refs(w):
        o=[]
        for i,k in enumerate(kinds):
            if w and acc[i]=='read': continue
            if k=='u': o.append((ps[i],args[i]))
            if k=='S': o+= [(ps[i]+'@a','s.a'),(ps[i]+'@b','s.b')]
        return o
    body=[];e=dict(env);v=0;names=[]
    def stmts(d):
        nonlocal v
        out=[]
        for _ in range(r.randint(1,4)):
            c=r.random(); w=refs(True); rd=refs(False)
            ts=[i for i,k in enumerate(kinds) if k=='T']
            if ts and c<.4 and d==0:
                i=ts[0]; arms=[]; now=e['t']; save=dict(e); res=None
                for a in 'ABC':
                    e.clear(); e.update(save); sub=[]
                    if w and r.random()<.7:
                        p,pl=r.choice(w); x=r.randrange(200); sub.append(f'store({p}, u8({x}));'); e[pl]=x
                    if acc[i]=='write' and r.random()<.5:
                        x=r.choice([('A',r.randrange(200)),('B',0),('C',r.randrange(200))]); sub.append(f'store({ps[i]}, T::{x[0]}'+(f'(u8({x[1]}))' if x[0]!='B' else '')+');'); e['t']=x
                    arms.append(('B' if a=='B' else f'{a}(q{a})')+' => { '+' '.join(sub)+' unit },')
                    if a==now[0]: res=dict(e)
                e.clear(); e.update(res); out.append(f'match {ps[i]} {{ '+' '.join(arms)+' };')
            elif w and c<.8:
                p,pl=r.choice(w); x=r.randrange(200); out.append(f'store({p}, u8({x}));'); e[pl]=x
            elif rd:
                p,pl=r.choice(rd); v+=1; out.append(f'let v{v} = read({p});'); names.append((v,e[pl]))
        return out
    body=stmts(0)
    rd=refs(False)
    if rd and (not names or r.random()<.7): p,pl=r.choice(rd); tail=f'read({p})'; ans=e[pl]
    elif names: k,ans=r.choice(names); tail=f'v{k}'
    else: tail='u8(7)';ans=7
    sig=', '.join(f'{p}: ref<{a},{dict(u="u8",S="S",T="T")[k]}>' for p,a,k in zip(ps,acc,kinds))
    ty={'x':'u8','y':'u8','s':'S','t':'T'}
    used=sorted({a.split('.')[0] for a in args})
    def actual(a): return {'s.a':'ws@a','s.b':'ws@b'}.get(a,'w'+a)
    call='f('+', '.join(actual(a) for a in args)+')'
    for u in reversed(used): call=f'loan_write({u}) {{ |w{u}| {call} }}'
    t=env['t']; L=f"let s = S {{ a: u8({env['s.a']}), b: u8({env['s.b']}) }}; let x = u8({env['x']}); let y = u8({env['y']}); let t = T::{t[0]}"+(f'(u8({t[1]}))' if t[0]!='B' else '')+';'
    look=r.choice(['o','s.a','s.b','x','y'])
    val=ans if look=='o' else e[look]; expr=look.replace('.','@')
    def prog(d): return H+f'fn f({sig}) -> u8 {{ '+' '.join(body)+f' {tail} }}\nexport(c) fn go() -> u8 {{ {L} let o = {call}; {expr} + u8({255-val+d}) }}\n'
    return prog(0), prog(1) if val else None, (len(set(args))<len(args) or ('s' in args and any(a[:2]=='s.' for a in args)), 'T' in kinds)
def run(b,p): return subprocess.run([b,'--check',p],capture_output=True,text=True,timeout=60)
if __name__=='__main__':
    r=random.Random(int(sys.argv[1])); C=collections.Counter(); bins=sys.argv[3:]
    for n in range(int(sys.argv[2])):
        g,b,k=gen(r)
        for kind,t in(('good',g),('bad',b)):
            if t is None: continue
            p=f'/tmp/p/rnd/c{os.getpid()}.nl'; open(p,'w').write(t); res=[run(x,p).returncode for x in bins]
            C[(kind,'meets' if k[0] else 'apart','sum' if k[1] else '-',*res)]+=1
            if kind=='bad' and 0 in res or res[0]!=0 and res[-1]==0 or any(x not in(0,1,2,3,4) for x in res): open(f'/tmp/p/rnd/BAD_{sys.argv[1]}_{n}_{kind}.nl','w').write(t)
            if kind=='good' and res[0]==0 and res[-1]!=0 and C['kept']<12: C['kept']+=1; open(f'/tmp/p/rnd/lost_{n}.nl','w').write(t)
    for k,v in sorted(C.items(),key=str): print(k,v)
