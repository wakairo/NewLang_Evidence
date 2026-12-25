# differential fuzz: random integer relations around span parameters. Oracle = own Python interpreter on small inputs.
import random,subprocess,sys,os,itertools,time
from concurrent.futures import ProcessPoolExecutor
NL=sys.argv[1]; SEED=int(sys.argv[2]); SECS=float(sys.argv[3])
PRE='''struct Part { off: usize, n: usize }
fn min(a: usize, b: usize) -> usize { if (a < b) { a } else { b } }
fn part(l: usize, o: usize) -> Part { if (o <= l) { Part { off: o, n: l - o } } else { Part { off: usize(0), n: usize(0) } } }
fn left(l: usize, o: usize) -> Option<usize> { if (o <= l) { Option<usize>::Some(l - o) } else { Option<usize>::None } }
'''
class Bad(Exception): pass
def sub(a,b):
    if a<b: raise Bad('sub')
    return a-b
def dv(a,b):
    if b==0: raise Bad('div')
    return a//b
def md(a,b):
    if b==0: raise Bad('mod')
    return a%b
def el(s,i):
    if not i<s[1]: raise Bad('el')
    return 0
def ss(s,o,n):
    if o+n>s[1]: raise Bad('ss')
    return (s[0]+o,n)
class G:
    def __init__(g,r,callee): g.r=r; g.n=0; g.callee=callee
    def nm(g): g.n+=1; return f'v{g.n}'
    def atom(g,V):
        r=g.r
        x=r.random()
        if x<.15: c=r.randrange(4); return f'usize({c})',str(c)
        if x<.35: s=r.choice(g.S); return f'len({s})',f'{s}[1]'
        v=r.choice(V[-4:] if r.random()<.6 else V); return v,v
    def cond(g,V):
        o=g.r.choice(['<','<=','>','>=','<','<=','==','!=']); a=g.atom(V); b=g.atom(V); return f'{a[0]} {o} {b[0]}',f'{a[1]} {o} {b[1]}'
    def guard(g,P,Q,x,op,y):
        # leave when `x op y` holds; mostly the right guard, sometimes a near miss or none
        r=g.r; k=r.random()
        if k<.10: return
        if k<.20: op={'<':'<=','<=':'<','>':'>=','>=':'>','==':'!='}[op] if op!='==' else '<='
        a,b=x,y
        if r.random()<.3: a,b=y,x; op={'<':'>','<=':'>=','>':'<','>=':'<=','==':'==','!=':'!='}[op]
        P.append(f'if ({a[0]} {op} {b[0]}) {{ return u8(0); }} else {{ unit }};'); Q.append(f'if {a[1]} {op} {b[1]}: return 0')
    def body(g,V,d,ind):
        r=g.r; I='  '*ind; P=[];Q=[]
        V=list(V)
        for _ in range(r.randrange(1,3)):
            k=r.random(); v=g.nm(); a=g.atom(V); b=g.atom(V)
            if k<.22:
                op=r.choice(['-','-','-','+','/','%'])
                if op=='-': g.guard(P,Q,a,'<',b)
                elif op=='+':
                    cap=(f'usize({r.choice([3,8])})',); cap=(cap[0],cap[0][6:-1])
                    for z in (a,b): g.guard(P,Q,z,'>',cap)
                else: g.guard(P,Q,b,'==',('usize(0)','0'))
                P.append(f'let {v} = {a[0]} {op} {b[0]};'); Q.append(f'{v} = '+{'-':f'sub({a[1]},{b[1]})','+':f'{a[1]}+{b[1]}','/':f'dv({a[1]},{b[1]})','%':f'md({a[1]},{b[1]})'}[op]); V.append(v)
            elif k<.40:
                c=g.cond(V); p1=g.pure(V,c); p2=g.atom(V)
                if r.random()<.4: p1,p2=p2,p1
                P.append(f'let {v} = if ({c[0]}) {{ {p1[0]} }} else {{ {p2[0]} }};'); Q.append(f'{v} = ({p1[1]}) if ({c[1]}) else ({p2[1]})'); V.append(v)
            elif k<.48: P.append(f'let {v} = min({a[0]}, {b[0]});'); Q.append(f'{v} = min({a[1]},{b[1]})'); V.append(v)
            elif k<.56:
                w=g.nm(); P.append(f'let Part {{ off: {v}, n: {w} }} = part({a[0]}, {b[0]});'); Q.append(f'{v},{w} = ({b[1]},{a[1]}-{b[1]}) if {b[1]}<={a[1]} else (0,0)'); V+= [v,w]
            elif k<.62:
                w=g.nm(); P.append(f'let {v}p = Part {{ off: {a[0]}, n: {b[0]} }}; let Part {{ n: {v}, off: {w} }} = {v}p;'); Q.append(f'{v},{w} = {b[1]},{a[1]}'); V+=[v,w]
            elif k<.70:
                e=g.atom(V); P.append(f'let {v} = match left({a[0]}, {b[0]}) {{ None => {{ {e[0]} }}, Some({v}q) => {{ {v}q }}, }};'); Q.append(f'{v} = {a[1]}-{b[1]} if {b[1]}<={a[1]} else {e[1]}'); V.append(v)
            elif k<.78:
                s=r.choice(g.S)
                g.guard(P,Q,a,'>',(f'len({s})',f'{s}[1]')); w=g.nm(); P.append(f'let {w} = len({s}) - {a[0]};'); Q.append(f'{w} = sub({s}[1],{a[1]})'); V.append(w); g.guard(P,Q,b,'>',(w,w))
                P.append(f'let {v} = subspan({s}, {a[0]}, {b[0]});'); Q.append(f'{v} = ss({s},{a[1]},{b[1]})'); g.S=g.S+[v]
            elif k<.90:
                c=g.cond(V); P.append(f'if ({c[0]}) {{ return u8(0); }} else {{ unit }};'); Q.append(f'if {c[1]}: return 0')
            elif k<.96:
                c=g.cond([f'{v}j']+V); e=g.atom(V)
                lim=r.randrange(1,4)
                P.append(f'let {v} = loop ({v}j = usize(0), {v}k = {a[0]}) {{ if ({v}j < usize({lim})) {{ if ({c[0]}) {{ break {v}j; }} else {{ unit }}; continue({v}j + usize(1), {b[0]}); }} else {{ break {v}k; }} }};')
                Q.append(f'{v}j=0; {v}k={a[1]}'); Q.append(f'while True:'); Q.append(f'  if {v}j<{lim}:'); Q.append(f'    if {c[1]}: {v}={v}j; break'); Q.append(f'    {v}j,{v}k={v}j+1,{b[1]}'); Q.append(f'  else: {v}={v}k; break'); V.append(v)
            elif g.callee:
                s=r.choice(g.S); u=r.choice(g.S); P.append(f'let {v} = g({s}, {u}, {a[0]}, {b[0]}, {g.atom(V)[0]});'); 
                t=P[-1]; import re
                args=re.match(r'let \w+ = g\((.*)\);',t).group(1); Q.append(f'g({re.sub(r"len[(](.+?)[)]",r"\1[1]",args).replace("usize","")})')
        S0=g.S
        if d>0:
            c=g.cond(V); g.S=S0; p,q=g.body(V,d-1,ind+1); g.S=S0
            if r.random()<.35: p2,q2=g.body(V,d-1,ind+1); g.S=S0
            else: p2,q2=['u8(0)'],['return 0']
            P.append(f'if ({c[0]}) {{ '+' '.join(p)+' } else { '+' '.join(p2)+' }')
            Q+= [f'if {c[1]}:']+['  '+x for x in q]+['else:']+['  '+x for x in q2]
        else:
            s=r.choice(g.S[-3:]); a=g.atom(V); g.guard(P,Q,a,'>=',(f'len({s})',f'{s}[1]')) if r.random()<.7 else None; P.append(f'read(element({s}, {a[0]}))'); Q.append(f'return el({s},{a[1]})')
        return P,Q
    def pure(g,V,c):
        r=g.r; a=g.atom(V); b=g.atom(V); x=r.random()
        # often use the operands of the guard
        import re
        t=c[0].split(' '); q=c[1].split(' ')
        if r.random()<.6: a,b=((t[0],q[0]),(t[2],q[2]))
        if r.random()<.5: a,b=b,a
        o=t[1]
        if r.random()<.7 and o in('<','<=','>','>='):
            hi,lo=((t[2],q[2]),(t[0],q[0])) if o[0]=='<' else ((t[0],q[0]),(t[2],q[2])); a,b=hi,lo; x*=.6
        elif r.random()<.7: return a
        if x<.6: return f'{a[0]} - {b[0]}',f'sub({a[1]},{b[1]})'
        if x<.75: return f'{a[0]} % {b[0]}',f'md({a[1]},{b[1]})'
        return a
def make(seed):
    r=random.Random(seed); src=PRE; py=''
    names=['f']
    if r.random()<.4: names=['g','f']
    for n in names:
        g=G(r,n=='f' and len(names)==2); g.S=['s','t']; p,q=g.body(['a','b','c'],r.randrange(0,3),1)
        src+=f'fn {n}(s: span<read,u8>, t: span<read,u8>, a: usize, b: usize, c: usize) -> u8 {{ '+' '.join(p)+' }\n'
        py+=f'def {n}(s,t,a,b,c):\n'+''.join('  '+x+'\n' for x in q)
    src+='fn main() -> unit { let a = Array<u8,3>{u8(1),u8(2),u8(3)}; let x = loan_read(a) { |r| f(array_span(r), subspan(array_span(r), usize(1), usize(1)), usize(1), usize(2), usize(0)) }; unit }\n'
    return src,py
def oracle(py):
    ns=dict(sub=sub,dv=dv,md=md,el=el,ss=ss); exec(py,ns); f=ns['f']
    for m,n,a,b,c in itertools.product((0,1,2,4),(0,1,3),range(6),range(6),(0,1,2,3,7)):
        try: f((0,m),(0,n),a,b,c)
        except Bad as e: return (m,n,a,b,c,str(e))
def work(k):
    t=time.time(); i=0; st={'n':0,'acc':0,'false':[],'safe_rej':0,'rej':0,'err':{}}; path=f'/tmp/w/fz/{SEED}_{k}.nl'
    while time.time()-t<SECS:
        sd=SEED*10**7+k*10**6+i; i+=1
        src,py=make(sd); open(path,'w').write(src)
        p=subprocess.run([NL,'--check',path],capture_output=True,text=True); st['n']+=1
        if p.returncode==0:
            st['acc']+=1; o=oracle(py)
            if o: st['false'].append((sd,o))
        else:
            import re
            m=re.search(r'\[([A-Z0-9-]+)\]',p.stderr+p.stdout); key=m.group(1) if m else 'rc%d'%p.returncode; st['err'][key]=st['err'].get(key,0)+1
            if i%10==0:
                st['rej']+=1; st['safe_rej']+= oracle(py) is None
    return st
if __name__=='__main__':
    if len(sys.argv)>4: s,p=make(int(sys.argv[4])); print(s); print(p); sys.exit()
    with ProcessPoolExecutor(4) as e: R=list(e.map(work,range(4)))
    import collections
    print('programs',sum(r['n'] for r in R),'accepted',sum(r['acc'] for r in R),'FALSE',sum(len(r['false']) for r in R),'sampled rejects safe on small inputs',sum(r['safe_rej'] for r in R),'/',sum(r['rej'] for r in R))
    c=collections.Counter()
    for r in R: c.update(r['err'])
    print(c.most_common(12)); print(sum((r['false'] for r in R),[])[:5])
