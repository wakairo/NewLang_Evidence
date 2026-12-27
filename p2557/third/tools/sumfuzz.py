"""sumfuzz.py NEWLANGC SEED N [--run K] [BASE]: arrays of a Copy sum. Every input
is tried in Python. A program that divides by zero for some input must be
refused. The accepted others are run and compared."""
import sys,random,subprocess,tempfile,os,collections,itertools,concurrent.futures as cf
class Ret(Exception): pass
class Div(Exception): pass
class G:
    def dv(s,v):
        d=('div',s.name('q'),v)
        return d if s.r.random()<.12 else ('if',('v>',v,0),[d],[])
    def __init__(s,r): s.r=r; s.n=0
    def name(s,p): s.n+=1; return p+str(s.n)
    def idx(s,sc): return s.r.choice(['i','j',0,1,2]+[k for k in sc if k[0]=='k']*3)
    def sv(s,sc):
        x=s.r.random()
        vs=[v for v in sc if v[0]=='v']
        if x<.15: return ('Z',None)
        t=s.r.choice('AB')
        if vs and s.r.random()<.35: return (t,s.r.choice(vs))
        return (t,s.r.choice([0,1,2,3,7,'n']) if s.r.random()<.8 else 0)
    def cond(s,sc):
        vs=[v for v in sc if v[0] in 'v']
        ks=[k for k in sc if k[0]=='k']
        c=[('c',),('==','i','j'),('<','i',s.r.choice([1,2])),('n>',s.r.choice([0,2]))]
        if vs: c+=[('v>',s.r.choice(vs),s.r.choice([0,0,0,1]))]*4
        if ks: c+=[('==',s.r.choice(ks),s.r.choice(['i','j',1]))]*2
        return s.r.choice(c)
    def block(s,sc,d,mode,loop):
        out=[]; sc=list(sc)
        for _ in range(s.r.choice([1,1,2] if d else [2,3,4])):
            x=s.r.random(); vs=[v for v in sc if v[0]=='v']
            if x<.28 and mode=='w': out.append(('store',s.idx(sc),s.sv(sc)))
            elif x<.40 and vs: out.append(s.dv(s.r.choice(vs)))
            elif x<.55 and d<2: out.append(('if',s.cond(sc),s.block(sc,d+1,mode,loop),s.block(sc,d+1,mode,loop)))
            elif x<.63 and d<2 and not loop:
                k=s.name('k'); out.append(('loop',k,s.block(sc+[k],d+1,mode,True)))
            elif x<.93 and d<3:
                p=s.name('p'); v=s.name('v'); kind='m' if mode=='r' and s.r.random()<.75 else 'c'
                arms=[]
                for t in 'ZAB': arms.append(s.block(sc+([v] if t!='Z' else []),d+1,mode,loop) if s.r.random()<.7 else [s.dv(v)] if t!='Z' else [])
                out.append(('match',kind,s.idx(sc),p,v,arms))
            elif x<.96 and loop and d>1: out.append(('cont',)); break
            elif loop and d>1: out.append(('brk',)); break
        return out
def lit(x): return x if isinstance(x,str) else 'u8(%d)'%x
def ix(x): return x if isinstance(x,str) else 'usize(%d)'%x
def sum_(v): return 'S::Z' if v[0]=='Z' else 'S::%s(%s)'%(v[0],lit(v[1]))
def cnd(c):
    if c[0]=='c': return 'c'
    if c[0]=='n>': return 'n > u8(%d)'%c[1]
    if c[0]=='v>': return '%s > u8(%d)'%(c[1],c[2])
    return '%s %s %s'%(ix(c[1]),c[0],ix(c[2]))
def ends(b): return bool(b) and (b[-1][0] in('ret','cont','brk') or (b[-1][0]=='if' and ends(b[-1][2]) and ends(b[-1][3])) or (b[-1][0]=='match' and all(ends(x) for x in b[-1][5])))
def em(b,ind,k,G_):
    o=[];P='    '*ind
    for z,s in enumerate(b):
        if s[0]=='store': o.append(P+'store(element(array_span(g), %s), %s);'%(ix(s[1]),sum_(s[2])))
        elif s[0]=='div': o.append(P+'let %s = u8(100) / %s;'%(s[1],s[2]))
        elif s[0]=='ret': o.append(P+'return u8(%d);'%s[1])
        elif s[0]=='brk': o.append(P+'break unit;')
        elif s[0]=='cont': o.append(P+'continue(%s + usize(1));'%k)
        elif s[0]=='if': o+= [P+'if (%s) {'%cnd(s[1]),em(s[2],ind+1,k,G_)]+[P+'} else {',em(s[3],ind+1,k,G_)]+[P+'};']
        elif s[0]=='loop':
            o+=[P+'loop (%s = usize(0)) {'%s[1],P+'    if (%s >= usize(3)) { break unit; } else { unit };'%s[1],em(s[2],ind+1,s[1],G_).rstrip(';')+';']
            if not ends(s[2]): o.append(P+'    continue(%s + usize(1));'%s[1])
            o.append(P+'};')
        else:
            _,kind,i,p,v,arms=s
            if kind=='m': o.append(P+'match element(array_span(g), %s) {'%ix(i))
            else: x=p+'x'; o+=[P+'let %s = read(element(array_span(g), %s));'%(x,ix(i)),P+'match %s {'%x]
            for t,a in zip('ZAB',arms):
                h=P+'    '+(t if t=='Z' else '%s(%s)'%(t,p if kind=='m' else v))+' => {'
                o.append(h)
                if kind=='m' and t!='Z': o.append(P+'        let %s = read(%s);'%(v,p))
                o.append(em(a,ind+2,k,G_)); o.append(P+'    }'+(',' if t!='B' else ''))
            o.append(P+'};')
        if ends([s]): break
    else: o.append(P+'unit') if not o or True else None
    return '\n'.join(o)
class Cont(Exception): pass
class Brk(Exception): pass
def run(b,t,E):
    ev=lambda x: E[x] if isinstance(x,str) else x
    for s in b:
        if s[0]=='store': t[ev(s[1])]=(s[2][0],ev(s[2][1]) if s[2][0]!='Z' else None)
        elif s[0]=='div':
            if E[s[2]]==0: raise Div
        elif s[0]=='ret': raise Ret(s[1])
        elif s[0]=='cont': raise Cont
        elif s[0]=='brk': raise Brk
        elif s[0]=='if':
            c=s[1]
            x=E['c'] if c[0]=='c' else E['n']>c[1] if c[0]=='n>' else E[c[1]]>c[2] if c[0]=='v>' else (ev(c[1])==ev(c[2]) if c[0]=='==' else ev(c[1])<ev(c[2]))
            run(s[2] if x else s[3],t,E)
        elif s[0]=='loop':
            for k in range(3):
                E[s[1]]=k
                try: run(s[2],t,E)
                except Cont: pass
                except Brk: break
        else:
            g,p=t[ev(s[2])]; E[s[4]]=p
            run(s[5]['ZAB'.index(g)],t,E)
        if ends([s]): raise AssertionError(s)
def ends_ok(b): pass
def prog(seed):
    r=random.Random(seed); g=G(r)
    init=[g.sv([]) for _ in range(3)]; own=r.random()<.35
    parts=[(m,g.block([],0,m,False)) for m in r.choice(['w','wr','wr','wrw','wwr'])]
    return init,own,parts
def one_run(p,a,i,j,c,n):
    init,own,parts=p; E=dict(i=i,j=j,c=c,n=n)
    t=list(a) if own else [(x,(n if y=='n' else y)) for x,y in init]
    try:
        for m,b in parts: run(b,t,E)
    except Ret as e: return e.args[0]
    h=0
    for x,y in t: h=(h*3+'ZAB'.index(x)*5+(y or 0))%251
    return h
def source(p):
    init,own,parts=p
    o=['sum S { Z, A(u8), B(u8), }','fn hash(a: Array<S,3>) -> u8 { loan_read(a) { |r| let h = loop (k = usize(0), h = u32(0)) { if (k >= usize(3)) { break h; } else { unit }; let s = read(element(array_span(r), k)); let x = match s { Z => { u32(0) }, A(v) => { u32(v) + u32(5) }, B(v) => { u32(v) + u32(10) } }; let y = h % u32(251); let z = y * u32(3); continue(k + usize(1), z + x); }; let m = h % u32(251); assert(m <= u32(250)); u8(m) } }',
    'fn f(a: Array<S,3>, i: usize, j: usize, c: bool, n: u8) -> u8 {','    if (i >= usize(3)) { return u8(0); } else { unit };','    if (j >= usize(3)) { return u8(0); } else { unit };']
    o.append('    let t = '+('a' if own else 'Array<S,3>{%s}'%', '.join(sum_(x) for x in init))+';')
    for m,b in parts:
        w='loan_write' if m=='w' else 'loan_read'
        o.append('    %s(t) { |g|\n%s\n    };'%(w,em(b,2,None,None)))
    o+=['    hash(t)','}']
    return '\n'.join(o)
AR=[[('Z',None),('A',0),('B',2)],[('A',1),('A',3),('B',0)],[('B',5),('Z',None),('A',0)]]
IN=[(a,i,j,c,n) for a in range(3) for i in range(3) for j in range(3) for c in (False,True) for n in (0,1,2,9)]
def main_src(res):
    o=['fn main() -> unit {']
    for (a,i,j,c,n),v in res:
        o.append('    { let a = Array<S,3>{%s}; let x = f(a, usize(%d), usize(%d), %s, u8(%d)); assert(x == u8(%d)); };'%(', '.join(sum_(x) for x in AR[a]),i,j,str(c).lower(),n,v))
    return '\n'.join(o+['}'])
CC='gcc-14 -std=c17 -O1 -fsanitize=address,undefined -fno-sanitize-recover=all -o'.split()
def work(a):
    exe,seed,runit,base=a
    p=prog(seed); bad=False; res=[]
    # A loan body that always returns is not a program shape of interest.
    if any(ends(b) for m,b in p[2]): return seed,'skip','',None
    for x in IN:
        try: res.append((x,one_run(p,AR[x[0]],*x[1:])))
        except Div: bad=True; break
        except RecursionError: return seed,'skip','',None
    src=source(p); m='fn main() -> unit { unit }'
    if not bad and runit: random.Random(seed).shuffle(res); m=main_src(res[:5])
    with tempfile.TemporaryDirectory() as d:
        f=d+'/p.nl'; open(f,'w').write(src+'\n'+m+'\n')
        def chk(e):
            try: q=subprocess.run([e,'--check',f],capture_output=True,text=True,timeout=60)
            except subprocess.TimeoutExpired: return 'TIMEOUT'
            return 'ok' if q.returncode==0 else (q.stderr.split('[')+[''])[1].split(']')[0] if '[' in q.stderr else 'CRASH%d'%q.returncode
        c=chk(exe); b=chk(base) if base else None; ran=''
        if c=='ok' and not bad and runit:
            q=subprocess.run([exe,f],capture_output=True,text=True)
            if q.returncode: ran='NOC '+q.stderr[:150]
            else:
                open(d+'/p.c','w').write(q.stdout)
                z=subprocess.run(CC+[d+'/p',d+'/p.c'],capture_output=True,text=True)
                if z.returncode: ran='CC '+z.stderr[:200]
                else:
                    z=subprocess.run([d+'/p'],capture_output=True,text=True,timeout=20); ran='run ok' if z.returncode==0 else 'WRONG'
    return seed,('bad ' if bad else 'good ')+c,ran,b
if __name__=='__main__':
    a=sys.argv[1:]; k=0
    if '--show' in a: print(source(prog(int(a[1])))+'\nfn main() -> unit { unit }'); sys.exit()
    if '--run' in a: z=a.index('--run'); k=int(a[z+1]); del a[z:z+2]
    exe,s,n=a[0],int(a[1]),int(a[2]); base=a[3] if len(a)>3 else None
    C=collections.Counter(); B=collections.Counter(); ex=collections.defaultdict(list)
    with cf.ProcessPoolExecutor(3) as x:
        for seed,c,ran,b in x.map(work,[(exe,i,k and i%k==0,base) for i in range(s,s+n)],chunksize=4):
            C[c]+=1; ex[c].append(seed)
            if ran: C[ran[:6]]+=1
            if ran and ran!='run ok': print(seed,ran)
            if b: B[c.split()[0]+' '+('ok' if b=='ok' else 'no')+'->'+('ok' if c.endswith('ok') else 'no')]+=1
            if c=='bad ok' or 'CRASH' in c or 'TIMEOUT' in c: print('!!',seed,c)
    for a,b in C.most_common(): print(b,a,ex[a][:6])
    print(dict(B))
