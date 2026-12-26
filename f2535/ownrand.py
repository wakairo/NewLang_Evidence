# 乱数で作る、持ち主を運ぶ直和の関数（同じ直和を返す関数、すべての腕が return で終わる関数、break の値、途中の抜け）。正しい本体を作り、0〜2か所を壊し、答えは ownsim.py が出す。
#   python3 ownrand.py 開始 終了 newlangc…     受理されたのに実行器が誤りを出したら !!!。断られた壊していない例は数だけ出す（PRINT=1 で本体）
import sys,random,re,collections,os
from owner import D1,chk
import ownsim
T={'Put':[('Done',None),('Full','H')],'Two':[('A','H'),('B','H'),('C',None)],'Num':[('Some1','H'),('Code','u8')],'Bufs':[('One','Buf'),('Both','Pair'),('Zero',None)],'Opt':[('None',None),('Some','H')]}
TN={'Opt':'Option<HeapArray<u8>>','H':'HeapArray<u8>'}
END={'H':'release_heap','Put':'endput','Two':'endtwo','Num':'endnum','Bufs':'endbufs','Pair':'endpair'}
class G:
    def __init__(s,r): s.r=r; s.k=0; s.plain=False; s.or_={}; s.ob={}
    def nv(s): s.k+=1; return f'v{s.k}'
    def cond(s): return s.r.choice(['c','d','i < n','n < m','c'])
    def con(s,t,v): return ('Option<HeapArray<u8>>' if t=='Opt' else t)+'::'+v
    def end(s,x,t):
        if t=='Opt': y=s.nv(); return f'match {x} {{ None => {{ unit }}, Some({y}) => {{ release_heap({y}) }}, }}'
        if t=='Buf': return f'endbufs(Bufs::One({x}))'
        return f'{END[t]}({x})'
    def build(s,t,own):   # an expression of type t; takes its owners out of own
        same=[x for x in own if own[x]==t]
        if t is None: return 'unit'
        if t=='N': return s.r.choice(['n','usize(1)'])
        if same and (t=='H' or s.r.random()<.5): x=s.r.choice(same); del own[x]; return x
        h=[x for x in own if own[x]=='H']; s.r.shuffle(h); L=[]
        for v,p in T[t]:
            if p is None: L.append(s.con(t,v))
            elif p=='u8': L.append(s.con(t,v)+'(u8(1))')
            elif p=='H' and h: L+=[(s.con(t,v),h[:1])]*3
            elif p=='Buf' and h: L+=[(s.con(t,v),h[:1],1)]*2
            elif p=='Pair' and len(h)>1: L+=[(s.con(t,v),h[:2],2)]*3
        e=s.r.choice(L)
        if isinstance(e,str): return e
        for x in e[1]: del own[x]
        if len(e)==2: return f'{e[0]}({e[1][0]})'
        return f'{e[0]}(Buf {{ data: {e[1][0]}, used: n }})' if e[2]==1 else f'{e[0]}(Pair {{ p: {e[1][0]}, q: {e[1][1]} }})'
    def tail(s,own,want,kind=''):   # finish: consume all, yield want
        own=dict(own)
        if kind=='return': own={**s.or_,**own}
        if kind=='break': own={**s.ob,**own}
        e=s.build(want,own)
        o=''.join(s.end(x,t)+'; ' for x,t in s.r.sample(list(own.items()),len(own)))
        if kind: return f'{o}{kind} {e};'
        return f'{o}{e}'
    def arms(s,own,want,d,kind,loop):   # one if or match over a subset of own; every arm consumes the subset
        sums=[x for x in own if own[x] in T]
        f=lambda o: s.block(o,want,d-1,kind,loop)
        if sums and s.r.random()<.7:
            x=s.r.choice(sums); t=own.pop(x); A=''
            for v,p in T[t]:
                if p is None: A+=f'{v} => {{ {f(own)} }}, '
                elif p=='u8': A+=f'{v}(e{s.nv()}) => {{ {f(own)} }}, '
                elif p=='H': y=s.nv(); A+=f'{v}({y}) => {{ {f({**own,y:"H"})} }}, '
                else:
                    y=s.nv()
                    if s.r.random()<.5: A+=f'{v}({y}) => {{ {f({**own,y:p})} }}, '
                    elif p=='Buf': A+=f'{v}({y}) => {{ let Buf {{ data, used }} = {y}; let {y}a = data; {f({**own,y+"a":"H"})} }}, '
                    else: A+=f'{v}({y}) => {{ let Pair {{ p, q }} = {y}; let {y}a = p; let {y}b = q; {f({**own,y+"a":"H",y+"b":"H"})} }}, '
            return f'match {x} {{ {A}}}'
        return f'if ({s.cond()}) {{ {f(dict(own))} }} else {{ {f(dict(own))} }}'
    def block(s,own,want,d,kind='',loop=False):
        r=s.r; own=dict(own); o=''
        for _ in range(r.randrange(0,3) if d>0 else 0):
            z=r.random(); h=[x for x in own if own[x]=='H']
            if z<.25 and len(own)<4:
                x=s.nv(); y=s.nv(); o+=f'let {x} = match try_heap_array<u8>({r.choice("nm")}) {{ None => {{ {s.tail(own,s.ret,"return")} }}, Some({y}) => {{ {y} }}, }}; '; own[x]='H'
            elif z<.45 and own:
                t=r.choice(list(T)); x=s.nv(); e=s.build(t,own); o+=f'let {x} = {e}; '; own[x]=t
            elif z<.6:
                k=s.tail(own,s.ret,'return') if r.random()<.7 or not loop else s.tail(own,s.brk,'break')
                o+=f'if ({s.cond()}) {{ {k} }} else {{ unit }}; '
            elif z<.85 and own:
                K=dict(r.sample(list(own.items()),r.randint(1,len(own)))); w=r.choice([None,'Put','Two','Num','Opt','Bufs']+(['H'] if 'H' in K.values() else []))
                for x in K: del own[x]
                O=(s.or_,s.ob); s.or_={**s.or_,**own}; s.ob={**s.ob,**own}
                if w=='H' and not [1 for x in K if K[x]=='H']: w=None
                if r.random()<.25 and w!='H' and d>1:
                    b=s.brk; s.brk=w; s.ob={}; x=s.nv(); u=f'loop (k = usize(0)) {{ if (k < i) {{ continue(k + usize(1)); }} else {{ {s.block(K,w,d-1,"break",True)} }} }}'; s.brk=b
                else:
                    keep=[x for x in K if K[x]=='H'][:1] if w=='H' else []
                    if keep: q=keep[0]; s.or_[q]=s.ob[q]=K.pop(q)
                    a=s.arms(K,None if keep else w,d,'',loop); u=a
                    if keep: own[keep[0]]='H'; w=None
                s.or_,s.ob=O
                if w: x=s.nv(); own[x]=w; o+=f'let {x} = {u}; '
                else: o+=u+'; '
            elif z<.93 and h:
                x=r.choice(h); g=r.choice('nm'); o+=f'if (i < {g}) {{ loan_read({x}) {{ |r| let t = array_span(r); if (i < len(t)) {{ see(read(element(t, i))) }} else {{ unit }} }}; unit }} else {{ unit }}; '
            elif s.h and [x for x in own if own[x]==s.h]:
                x=r.choice([x for x in own if own[x]==s.h]); y=s.nv(); del own[x]; o+=f'let {y} = h({x}, n, m, i, c, d); '; own[y]=s.h
        if d>0 and r.random()<.6: return o+s.arms(own,want,d,kind,loop)
        return o+s.tail(own,want,kind)
    def prog(s):
        r=s.r; t=r.choice(list(T)); s.h=None; u=s.plain and r.choice(['unit','usize']); s.ret={'unit':None,'usize':'N'}.get(u,t); w=s.ret; s.brk=None; n=TN.get(t,t)
        two=r.random()<.25; own={'s':t}
        if two: own['s2']=t
        s.one=r.random()<.4 and not two
        k=r.choice(['','return','return'])
        b=s.block(own,w if u else t,3,k); y=s.nv()
        sig='s: '+n+(', s2: '+n if two else '')+('' if s.one else ', n: usize, m: usize, i: usize, c: bool, d: bool')
        if s.one: b=f'let n = usize({r.choice([0,2,4])}); let m = usize({r.choice([1,3])}); let i = usize({r.choice([0,2])}); let c = cc(); let d = c; '+b
        s.h=None; s.ret=None; s.brk=None
        a=' let a = match try_heap_array<u8>(n) { None => { return unit; }, Some(za) => { za }, };'
        own={'a':'H'}; e=s.build(t,own); call=[e]
        if two: call.append(s.con(t,{'Put':'Done','Two':'C','Num':'Code','Bufs':'Zero','Opt':'None'}[t])+('(u8(2))' if t=='Num' else ''))
        q=', '.join(call+([] if s.one else ['n','m','i','c','d']))
        if not u: own['z']=t
        f=f'{a} let z = h({q}); {s.block(own,None,1)}'
        if u: n=u; f=f.replace(' let z = h(',' h(' if u=='unit' else ' let z = h(',1)
        return f'fn cc() -> bool {{ true }}\nfn h({sig}) -> {n} {{ {b} }}\nfn f(n: usize, m: usize, i: usize, c: bool, d: bool) -> unit {{{f} }}\n'
def hurt(r,t):
    head,body=t.split('fn h(',1); z=r.random()
    m=list(re.finditer(r'\b(release_heap|end\w+)\((\w+)\)',body))
    if z<.25 and m: q=r.choice(m); return head+'fn h('+body[:q.start()]+'unit'+body[q.end():]
    if z<.4 and m: q=r.choice(m); return head+'fn h('+body[:q.start()]+q[0]+'; '+body[q.start():]
    if z<.55:
        m=list(re.finditer(r'(Put::Full|Two::[AB]|Num::Some1|Option<HeapArray<u8>>::Some)\(\w+\)',body))
        if m: q=r.choice(m); return head+'fn h('+body[:q.start()]+{'P':'Put::Done','T':'Two::C','N':'Num::Code(u8(1))','O':'Option<HeapArray<u8>>::None'}[q[0][0]]+body[q.end():]
    if z<.65:
        body2=body.replace('if (i < len(t)) { see(read(element(t, i))) } else { unit }','see(read(element(t, i)))',1); return head+'fn h('+body2
    v=[x for x in re.finditer(r'\bv\d+[ab]?\b(?!\) =>| =)',body)]
    if len(v)>1: a,b=r.sample(v,2); return head+'fn h('+body[:a.start()]+b[0]+body[a.end():]
    return t
def one(seed):
    r=random.Random(seed); t=G(r).prog(); w=seed%3
    for _ in range(w): t=hurt(r,t)
    return t,w
def sim(t):
    try: return ownsim.judge(D1+t)
    except (KeyError,AssertionError,IndexError,TypeError,AttributeError) as e: return {'odd'}
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); c=collections.Counter()
    for i in range(a,b):
        t,w=one(i); s=None
        for k in sys.argv[3:]:
            q=chk(k,D1+t+'fn main() -> unit { unit }\n'); ok=q=='OK'
            if ok or w==0:
                if s is None: s=sim(t)
            c['whole' if w==0 else 'hurt','ok' if ok else q if w==0 else 'refused']+=1
            if q=='CRASH' or ok and s: print('!!!',i,q,s,t)
            if w==0 and s: print('gen',i,s); 
            if w==0 and not ok and os.environ.get('PRINT'): print(' x ',i,q,t)
    print(a,b,dict(c))
