# 統合の版（#2585）の審査。入れ子のくり返しと、配列の入替え（A10）を混ぜた乱数。独立の実行器と、生成したC（ASan/UBSan）で確かめる
#   python3 nestfuzz.py newlangc 本数 [種] [--nocc]
# 長さや値を確かめた後、割り算と添字の前に、入替え・書込み・別名を通した書込み・呼出しをはさむ。忘れるはずの事実を、3割は「まだ正しい」と思って使う
import sys,random,collections,subprocess,tempfile,os
from concurrent.futures import ProcessPoolExecutor
IDLE='--idle' in sys.argv       # 呼ばれる側 h では入替えをしない（使い回しが働く）
AGAIN='--again' in sys.argv     # 同じ呼出しを重ねる
HEAD='struct T { data: HeapArray<usize>, used: usize }\nfn end(t: T) -> unit { let T { data, used } = t; release_heap(data) }\nfn rep(t: ref<write,T>, n: usize) -> unit { if (n < usize(9)) { match try_heap_array<usize>(n) { None => { unit }, Some(h) => { release_heap(replace(t@data, h)); unit }, } } else { unit } }\n'
class G:
    def __init__(s,R): s.R=R; s.n=0; s.fs=[]
    def new(s,p='v'): s.n+=1; return f'{p}{s.n}'
    # env: vars, spans{名:元}, lt{(変数,場所か範囲)}, nz{変数}, un{場所: その used を0でないと信じる}
    def env(s): return {'v':['i','j'],'s':{},'lt':set(),'nz':set(),'un':set(),'ln':{},'el':set()}
    def cp(s,e): return {k:(type(x)(x)) for k,x in e.items()}
    def forget(s,e,w,data=True):
        if s.R.random()<.3: return
        if data:
            e['lt']={(v,p) for v,p in e['lt'] if p not in 'wx'} if s.R.random()<.8 else {(v,p) for v,p in e['lt'] if p!=w}
            e['el']=set()
            for a in [a for a,b in e['s'].items() if b in 'wx']: del e['s'][a]
        else: e['un']=set() if s.R.random()<.8 else e['un']-{w}
    def val(s,e): return s.R.choice(e['v']) if s.R.random()<.6 else s.R.choice([0,0,1,2,3])
    def block(s,e,n,d,lp=0):
        R=s.R; o=[]
        for _ in range(n):
            k=R.random(); w=R.choice('wx'); S=R.choice(list(e['s'])+['w','x'])
            if k<.08: v=s.new(); o.append(('len',v,S)); e['v'].append(v); e['ln'][v]=S
            elif k<.16: v=s.new(); o.append(('used',v,w)); e['v'].append(v); w in e['un'] and e['nz'].add(v)
            elif k<.24: x=s.val(e); o.append(('setu',w,x)); s.forget(e,w,False); (x in e['nz'] or (isinstance(x,int) and x)) and e['un'].add(w)
            elif k<.36:
                if IDLE and not s.fs: continue
                o.append(('rep',w,s.val(e) if R.random()<.4 else R.choice([0,1,2,3,4]),R.random()<.5)); s.forget(e,w)
            elif k<.41: a=s.new('s'); o.append(('span',a,w)); e['s'][a]=w; e['lt']|={(v,a) for v,p in e['lt'] if p==w}
            elif k<.58:
                c=[(v,p) for v,p in e['lt'] if p in 'wx' or p in e['s']]
                if c:
                    v,p=R.choice(sorted(c))
                    if R.random()<.5: x=s.new(); o.append(('get',x,p,v)); e['v'].append(x); (p,v) in e['el'] and e['nz'].add(x)
                    else:
                        x=s.val(e); o.append(('put',p,v,x))
                        if x in e['nz'] or (isinstance(x,int) and x): e['el'].add((p,v))
                        elif R.random()<.7: e['el']=set()
                if c and R.random()<.35:      # 確かめる、入替えをはさむ、読んで割る
                    v,p=R.choice(sorted(c)); x,y=s.new(),s.new(); mid=R.choice([[],[('rep',R.choice('wx'),R.choice([3,4,8]),True)],[('put',R.choice([p,'w','x']),v,0)],[('setu','w',0)]])
                    if (p,v) in e['el']: o+=mid+[('if',('lt',v,p),[('get',x,p,v),('div',y,x)],[])]
                    else: o+=[('if',('lt',v,p),[('get',x,p,v),('if',('nz',x),mid+[('if',('lt',v,p),[('get',y,p,v),('div',s.new(),y)],[])],[])],[])]
            elif k<.66:
                c=[v for v in e['v'] if v in e['nz']]
                if c: x=s.new(); o.append(('div',x,R.choice(c))); e['v'].append(x)
            elif k<.86 and d:
                h=R.random(); a=s.cp(e); b=s.cp(e); v=R.choice(e['v'])
                if h<.6: c=('lt',v,S); a['lt'].add((v,S)); [a['lt'].add((v,q)) for q,p in e['s'].items() if p==S and R.random()<.5]; S in e['s'] and R.random()<.5 and a['lt'].add((v,e['s'][S]))
                elif h<.8: c=('nz',v); a['nz'].add(v)
                else: c=('eq',v,R.randint(0,3)); c[2] and a['nz'].add(v); b['nz']|=set() if c[2] else {v}
                A=s.block(a,R.randint(1,4),d-1,lp); B=s.block(b,R.randint(0,2),d-1,lp); q=R.random()
                if q<.15: B=B+[('ret',s.val(b))]
                elif q<.25 and lp: B=B+[('brk',)]
                elif q<.32 and lp: B=B+[('next',s.val(b))]
                o.append(('if',c,A,B))
                if B and B[-1][0] in('ret','brk','next'): e['lt']|={t for t in a['lt'] if t[0] in e['v'] and (t[1] in 'wx' or t[1] in e['s'])}; e['nz']|={v for v in a['nz'] if v in e['v']}
            elif k<.96 and d:
                i,c=s.new('k'),s.new('c'); a=s.cp(e); a['v']+=[i,c]; h=R.random()
                if h<.45: B=('live',S); a['lt'].add((i,S))
                elif h<.75 and e['ln']: v=R.choice(sorted(e['ln'])); B=('var',v); p=e['ln'][v]; (p in 'wx' or p in a['s']) and a['lt'].add((i,p))
                else: B=('con',R.randint(1,3))
                x=s.val(e); (x in e['nz'] or (isinstance(x,int) and x)) and R.random()<.6 and a['nz'].add(c)
                if isinstance(x,str): [a['lt'].add((c,p)) for v,p in e['lt'] if v==x and R.random()<.6]
                A=s.block(a,R.randint(2,5),d-1,lp+1); r=s.new(); o.append(('loop',r,i,c,x,B,A,s.val(a),R.random()<.5)); e['v'].append(r)
                if any(t[0] in('rep','call') for t in walk(A)): s.forget(e,'w')
                if any(t[0] in('setu','call') for t in walk(A)): s.forget(e,'w',False)
            elif s.fs: f=R.choice(s.fs); x=s.new(); o.append(('call',x,f,R.choice(['wx','xw','ww','xx','wx']),s.val(e),s.val(e))); e['v'].append(x); s.forget(e,'w'); s.forget(e,'w',False)
        return o
    def again(s,b):      # 同じ呼出しを、同じ形でもう一度、別の場所で行う（答えの使い回し #2567）
        R=s.R
        for t in list(b):
            if t[0]=='if': s.again(t[2]); s.again(t[3])
            if t[0]=='loop': s.again(t[6])
            if (t[0]=='call' or (t[0]=='rep' and t[3])) and R.random()<.7:
                for _ in range(R.randint(1,2)):
                    u=('call',s.new())+t[2:] if t[0]=='call' else t; i=b.index(t); e=len(b)-(1 if b[-1][0] in('ret','brk','next') else 0)
                    b.insert(R.randint(min(i+1,e),e),u)
    def make(s):
        P={}
        for f in ['h','f'][0 if IDLE else s.R.randint(0,1):]:
            e=s.env(); b=s.block(e,s.R.randint(4,8),3 if f=='f' else 2); AGAIN and s.again(b); P[f]=(b,s.val(e)); s.fs.append(f)
        m=[(s.R.choice(['wx','xw','ww','wx']),s.R.randint(0,3),s.R.randint(0,3)) for _ in range(s.R.choice([1,1,2]))]
        return P,m,[(s.R.randint(0,4),s.R.randint(0,3)) for _ in 'wx']
def walk(b):
    for t in b:
        yield t
        if t[0]=='if': yield from walk(t[2]); yield from walk(t[3])
        if t[0]=='loop': yield from walk(t[6])
def a(x): return f'usize({x})' if isinstance(x,int) else x
def sp(S): return f'array_span({S}@data)' if S in 'wx' else S
def text(b,nxt=None):
    o=[]
    for t in b:
        k=t[0]
        if k=='len': o.append(f'let {t[1]} = len({sp(t[2])});')
        elif k=='used': o.append(f'let {t[1]} = read({t[2]}@used);')
        elif k=='setu': o.append(f'store({t[1]}@used, {a(t[2])});')
        elif k=='rep':
            if t[3] or isinstance(t[2],str): o.append(f'rep({t[1]}, {a(t[2])});')
            else: o.append(f'match try_heap_array<usize>({a(t[2])}) {{ None => {{ unit }}, Some(h) => {{ release_heap(replace({t[1]}@data, h)); unit }}, }};')
        elif k=='span': o.append(f'let {t[1]} = array_span({t[2]}@data);')
        elif k=='get': o.append(f'let {t[1]} = read(element({sp(t[2])}, {t[3]}));')
        elif k=='put': o.append(f'store(element({sp(t[1])}, {t[2]}), {a(t[3])});')
        elif k=='div': o.append(f'let {t[1]} = usize(9) / {t[2]};')
        elif k=='call': o.append(f'let {t[1]} = {t[2]}({t[3][0]}, {t[3][1]}, {a(t[4])}, {a(t[5])});')
        elif k=='ret': o.append(f'return {a(t[1])};')
        elif k=='brk': o.append(f'break {nxt[1]};')
        elif k=='next': o.append(f'continue({nxt[0]} + usize(1), {a(t[1])});')
        elif k=='if':
            c=t[1]; q={'lt':lambda:f'{c[1]} < len({sp(c[2])})','nz':lambda:f'{c[1]} != usize(0)','eq':lambda:f'{c[1]} == usize({c[2]})'}[c[0]]()
            u=lambda b:'' if b and b[-1][0] in('ret','brk','next') else ' unit'
            o.append(f'if ({q}) {{ {text(t[2],nxt)}{u(t[2])} }} else {{ {text(t[3],nxt)}{u(t[3])} }};')
        elif k=='loop':
            _,r,i,c,x,B,A,y,early=t; q=f'{i} < '+(f'len({sp(B[1])})' if B[0]=='live' else a(B[1])); I=text(A,(i,c))
            nx=f'continue({i} + usize(1), {a(y)});'
            o.append(f'let {r} = loop ({i} = usize(0), {c} = {a(x)}) {{ '+(f'if ({q}) {{ unit }} else {{ break {c}; }}; {I} {nx}' if early else f'if ({q}) {{ {I} {nx} }} else {{ break {c}; }}')+' };')
    return ' '.join(o)
def program(P,m,ini,ans=None):
    o=HEAD
    for f,(b,r) in P.items(): o+=f'fn {f}(w: ref<write,T>, x: ref<write,T>, i: usize, j: usize) -> usize {{ {text(b)} {a(r)} }}\n'
    c=' '.join(f'let z{k} = f({p[0]}, {p[1]}, usize({i}), usize({j}));'+(f' assert(z{k} == usize({ans[k]}));' if ans else '') for k,(p,i,j) in enumerate(m))
    return o+f'fn main() -> unit {{ match try_heap_array<usize>(usize({ini[0][0]})) {{ None => {{ unit }}, Some(d) => {{ let t = T {{ data: d, used: usize({ini[0][1]}) }}; match try_heap_array<usize>(usize({ini[1][0]})) {{ None => {{ unit }}, Some(e) => {{ let u = T {{ data: e, used: usize({ini[1][1]}) }}; loan_write(t) {{ |w| loan_write(u) {{ |x| {c} unit }} }}; end(u) }}, }}; end(t) }}, }} }}\n'
class Bad(Exception): pass
class Long(Exception): pass
class Ret(Exception): pass
class Brk(Exception): pass
class Nxt(Exception): pass
def execute(P,m,ini):
    T=[{'d':[0]*n,'u':u} for n,u in ini]; st=[0]
    def go(b,E):
        A=lambda x:x if isinstance(x,int) else E[x]
        S=lambda s:T[E[s]]['d'] if s in 'wx' else E[s]
        for t in b:
            st[0]+=1; k=t[0]
            if st[0]>20000: raise Long()
            if k=='len': E[t[1]]=len(S(t[2]))
            elif k=='used': E[t[1]]=T[E[t[2]]]['u']
            elif k=='setu': T[E[t[1]]]['u']=A(t[2])
            elif k=='rep':
                n=A(t[2])
                if n<9: old=T[E[t[1]]]['d']; T[E[t[1]]]['d']=[0]*n; dead.append(old)
            elif k=='span': E[t[1]]=T[E[t[2]]]['d']
            elif k in('get','put'):
                p=S(t[2] if k=='get' else t[1]); i=A(t[3] if k=='get' else t[2])
                if any(q is p for q in dead): raise Bad('解放した範囲')
                if i>=len(p): raise Bad('範囲の外')
                if k=='get': E[t[1]]=p[i]
                else: p[i]=A(t[3])
            elif k=='div':
                if not E[t[2]]: raise Bad('0で割る')
                E[t[1]]=9//E[t[2]]
            elif k=='call': E[t[1]]=fn(t[2],{'w':E[t[3][0]],'x':E[t[3][1]],'i':A(t[4]),'j':A(t[5])})
            elif k=='ret': raise Ret(A(t[1]))
            elif k=='brk': raise Brk()
            elif k=='next': raise Nxt(A(t[1]))
            elif k=='if':
                c=t[1]; q=A(c[1])<len(S(c[2])) if c[0]=='lt' else A(c[1])!=0 if c[0]=='nz' else A(c[1])==c[2]; go(t[2] if q else t[3],E)
            elif k=='loop':
                _,r,i,c,x,B,body,y,_=t; E[i]=0; E[c]=A(x)
                while E[i]<(len(S(B[1])) if B[0]=='live' else A(B[1])):
                    st[0]+=1
                    if st[0]>20000: raise Long()
                    j=E[i]
                    try: go(body,E); z=A(y)
                    except Brk: break
                    except Nxt as q: z=q.args[0]
                    E[i]=j+1; E[c]=z
                E[r]=E[c]
    def fn(f,E):
        b,r=P[f]
        try: go(b,E); return r if isinstance(r,int) else E[r]
        except Ret as q: return q.args[0]
    dead=[]; out=[]
    try:
        for p,i,j in m: out.append(fn('f',{'w':'wx'.index(p[0]),'x':'wx'.index(p[1]),'i':i,'j':j}))
        return 'ok',out
    except Bad as e: return 'bad',str(e)
    except Long: return 'long',None
def one(q):
    k,seed,cc=q; P,m,ini=G(random.Random(seed)).make(); r,ans=execute(P,m,ini)
    if r=='long': return seed,'長い',None
    t=program(P,m,ini,ans if r=='ok' else None); nest=any(x[0]=='loop' and any(y[0]=='loop' for y in walk(x[6])) for b,_ in P.values() for x in walk(b)); rp=any(x[0]=='rep' for b,_ in P.values() for x in walk(b))
    with tempfile.TemporaryDirectory() as d:
        p=d+'/a.nl'; open(p,'w').write(t); z=subprocess.run([k,p],capture_output=True,text=True)
        if z.returncode:
            c=z.stderr[z.stderr.find('[')+1:z.stderr.find(']')]
            return seed,('誤りを断る ' if r=='bad' else '他を断る ')+c,z.stderr[:200] if c.startswith(('P2-','P5-EXP')) or 'internal' in z.stderr or z.returncode not in(2,3) else None
        if r=='bad': return seed,'誤受理',ans
        w='受理'+('・入れ子' if nest else '')+('・入替え' if rp else '')
        if not cc: return seed,w,None
        open(d+'/a.c','w').write(z.stdout)
        z=subprocess.run(['gcc-14','-w','-std=c17','-O0','-fsanitize=address,undefined','-fno-sanitize-recover=all',d+'/a.c','-o',d+'/a'],capture_output=True,text=True)
        if z.returncode: return seed,'gccが断る',z.stderr[:300]
        z=subprocess.run([d+'/a'],capture_output=True,text=True); return (seed,w,None) if z.returncode==0 else (seed,'答えが違う',z.stderr[:300])
def two(q):              # 2つの版の合否、符号、場所、C を比べる
    k,l,seed=q; P,m,ini=G(random.Random(seed)).make(); r,_=execute(P,m,ini); t=program(P,m,ini)
    with tempfile.TemporaryDirectory() as d:
        p=d+'/a.nl'; open(p,'w').write(t); x,y=(subprocess.run([c,p],capture_output=True,text=True) for c in(k,l)); L=lambda z:z.stderr.split('\n')[0]
    if y.returncode==0 and r=='bad': return seed,'新しい版が誤受理',L(x)
    if (x.returncode==0)!=(y.returncode==0): return seed,'合否が違う',L(x)+' / '+L(y)
    if L(x)!=L(y): return seed,'診断が違う',L(x)+' / '+L(y)
    return seed,('受理' if x.returncode==0 else '断る')+('、Cも同じ' if x.stdout==y.stdout else '、Cが違う'),None
def main():
    if '--two' in sys.argv:
        k,l,n,s0=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); c=collections.Counter()
        with ProcessPoolExecutor(2 if '-2' in sys.argv else 4) as p:
            for seed,w,m in p.map(two,[(k,l,s0+j) for j in range(n)],chunksize=16):
                c[w]+=1
                if m and c[w]<4: print('!!!',w,'種',seed,m[-330:],flush=True)
        return print(dict(c))
    k=sys.argv[1]; n=int(sys.argv[2]); s0=int(sys.argv[3]) if len(sys.argv)>3 and sys.argv[3].isdigit() else 1; c=collections.Counter()
    import time; t0=time.time(); W=4 if '-2' not in sys.argv else 2
    with ProcessPoolExecutor(W) as p:
        for seed,w,m in p.map(one,[(k,s0+j,'--nocc' not in sys.argv) for j in range(n)],chunksize=16):
            c[w]+=1
            if m and c[w]<4: print('!!!',w,'種',seed,m)
    for w,x in c.most_common(): print(x,w)
if __name__=='__main__': main()
