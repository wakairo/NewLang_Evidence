# くり返しの中の return（#2544）。同じ仕事を return・break の値・旗で書いた3つ組、近い悪い例、乱数。答えは f2535/ownsim.py（コンパイラを使わない実行器）でも確かめる。
#   python3 loopret.py [-v] newlangc…            3つ組と手書きの悪い例（!!! 誤受理、 x  正しいのに拒否）
#   python3 loopret.py --check                    答えを実行器で確かめる
#   python3 loopret.py --run newlangc             受理した正しい例を、確保の失敗を1つずつ入れて ASan/LSan で動かす
#   python3 loopret.py --value newlangc           4つの書き方の値を、400通りの入力で比べる
#   python3 loopret.py --rand 開始 終了 newlangc…  乱数（受理されたのに実行器が誤りを出したら !!!）
import sys,os,random,collections,re,subprocess,tempfile
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../f2535'))
import owner,ownsim,ownrand
from owner import D1,A,A2,chk
P='sum Pos { At(usize), Missing }\nsum Flag { Yes, No }\nfn two(b: HeapArray<u8>, k: usize) -> unit { release_heap(b) }\nfn see8(x: usize) -> unit { unit }\n'
DD=D1+P
H='HeapArray<u8>'; OP=f'Option<{H}>'; AR='n: usize, m: usize, i: usize, c: bool, d: bool'; AV='n, m, i, c, d'
al=lambda no,yes: f'match try_heap_array<u8>(n) {{ None => {{ {no} }}, Some(z) => {{ {yes} }}, }}'
# 名前: (仮引数, 結果, 見つけた時の片付け, 値, 見つからない時の片付け, 値, 呼ぶ側の実引数, 結果の片付け)
R0='release_heap(a); '; EH=lambda e,x: f'match {e} {{ None => {{ unit }}, Some({x}) => {{ release_heap({x}) }}, }}'
T={
'usize':('','usize','','K','','usize(9)','','see8(@)'),
'flag':('','Flag','','Flag::Yes','','Flag::No','','match @ { Yes => { unit }, No => { unit }, }'),
'pos':('','Pos','','Pos::At(K)','','Pos::Missing','','match @ { At(q) => { see8(q) }, Missing => { unit }, }'),
'unit/own':(f'a: {H}, ','unit',R0,'unit',R0,'unit','a, ','@'),
'usize/own':(f'a: {H}, ','usize',R0,'K',R0,'usize(9)','a, ','see8(@)'),
'pos/own':(f'a: {H}, ','Pos',R0,'Pos::At(K)',R0,'Pos::Missing','a, ','match @ { At(q) => { see8(q) }, Missing => { unit }, }'),
'put/found':(f'a: {H}, ','Put','','Put::Full(a)',R0,'Put::Done','a, ','endput(@)'),
'put/lost':(f'a: {H}, ','Put',R0,'Put::Done','','Put::Full(a)','a, ','endput(@)'),
'put/both':(f'a: {H}, ','Two','','Two::A(a)','','Two::B(a)','a, ','endtwo(@)'),
'option':(f'a: {H}, ',OP,'',OP+'::Some(a)',R0,OP+'::None','a, ',EH('@','q')),
'heap':(f'a: {H}, b: {H}, ',H,'release_heap(b); ','a',R0,'b','a, b, ','release_heap(@)'),
'two':(f'a: {H}, b: {H}, ','Two','release_heap(b); ','Two::A(a)',R0,'Two::B(b)','a, b, ','endtwo(@)'),
'pair':(f'a: {H}, b: {H}, ','Bufs','','Bufs::Both(Pair { p: a, q: b })',R0,'Bufs::One(Buf { data: b, used: n })','a, b, ','endbufs(@)'),
'sum':('s: Put, ','Put','','s','endput(s); ','Put::Done','Put::Full(a), ','endput(@)'),
'num':(f'a: {H}, ','Num',R0,'Num::Code(u8(3))','','Num::Some1(a)','a, ','endnum(@)'),
}
def loop(hit,go,end): return f'loop (k = usize(0)) {{ if (k < i) {{ if (k == m) {{ {hit} }} else {{ unit }}; {go}continue(k + usize(1)); }} else {{ {end} }} }}'
def body(t,form,go=''):
    _,r,s1,v1,s2,v2,_,_=T[t]; k=lambda v,x: v.replace('K',x)
    if form=='return': return loop(f'{s1}return {k(v1,"k")};',go,'break unit;')+f'; {s2}{v2}'
    if form=='return-both': return loop(f'{s1}return {k(v1,"k")};',go,f'{s2}return {v2};')
    if form=='break': return loop(f'{s1}break {k(v1,"k")};',go,f'{s2}break {v2};')
    return 'let e = '+loop('break k;',go,'break k;')+f'; if (e < i) {{ {s1}{k(v1,"e")} }} else {{ {s2}{v2} }}'
def prog(h,t,params=None):
    p,r,_,_,_,_,a,e=T[t]; mk=A2+' ' if 'b, ' in a else A()+' ' if 'a' in a else ' '
    if '\n' in h: x,h=h.split('\n')
    else: x=''
    return DD+(x and x+'\n')+f'fn h({p}{AR}) -> {r} {{ {h} }}\nfn f({AR}) -> unit {{{mk}{"let y = " if r!="unit" else ""}h({a}{AV}); {e.replace("@","y") if r!="unit" else "unit"} }}\nfn main() -> unit {{ MAIN unit }}\n'
S={}
LOOK='if (c) { see8(k) } else { unit }; '
INNER='let w = '+al('0RET','z').replace('0RET','%s')+'; release_heap(w); '
for t in T:
    for form in('return','return-both','break','flag'):
        S[f'triple/{t}/{form}/ok']=prog(body(t,form),t); S[f'triple/{t}/{form}/look/ok']=prog(body(t,form,LOOK),t)
    # 各周で確保して終える。確保に失敗したら途中で返す
    s2,v2=T[t][4:6]
    S[f'inner/{t}/ok']=prog(body(t,'return',INNER%f'{s2}return {v2};'),t)
    S[f'inner/{t}/leak-next/bad/leak']=prog(body(t,'return',(INNER%f'{s2}return {v2};').replace('release_heap(w); ','')),t)
    S[f'inner/{t}/leak-return/bad/leak']=prog(body(t,'return').replace('if (k == m) { ','let w = '+al(f'{s2}return {v2};','z')+'; if (k == m) { ').replace('else { unit }; continue','else { unit }; release_heap(w); continue'),t)
    S[f'inner/{t}/both-end/ok']=prog(body(t,'return').replace('if (k == m) { ','let w = '+al(f'{s2}return {v2};','z')+'; if (k == m) { release_heap(w); ').replace('else { unit }; continue','else { unit }; release_heap(w); continue'),t)
    p,r,s1,v1,s2,v2,a,e=T[t]
    if not a or r=='unit' and 0: continue
    X=lambda n,h: S.__setitem__(f'{n[0]}/{t}/{n[1]}',prog(h,t)); B=body(t,'return')
    if s1:
        X(('hit','forget/bad/leak'),B.replace(s1,'',1)); X(('hit','forget-both/bad/leak'),body(t,'return-both').replace(s1,'',1))
    if s2: X(('end','forget/bad/leak'),B[::-1].replace((s2)[::-1],'',1)[::-1])
    X(('hit','twice/bad/twice'),B.replace('{ '+s1+'return','{ '+(s1 or ('endput(s); ' if a.startswith('Put') else R0))+s1+'return',1))
    gone='endput(s); ' if a.startswith('Put') else R0
    X(('next','moved/bad/after'),B.replace('continue(k',gone+'continue(k',1))                      # 1回目の周で終えた物を次の周で使う
    X(('next','moved-some/bad/after'),B.replace('continue(k','if (c) { '+gone+'unit } else { unit }; continue(k',1))
    X(('next','keep-value/bad/after'),B.replace('return '+v1.replace('K','k')+';','let y9 = '+v1.replace('K','k')+'; '+e.replace('@','y9')+';',1)) if v1 not in('unit','K') else None
    X(('after','used/bad/after'),B.replace('; '+s2+v2,'; '+gone+s2+v2,1) if s2 or v2.find('a')>=0 else B)
    x='s' if a.startswith('Put') else 'a'
    if x=='a':
        X(('lent','return/bad/lent'),B.replace('{ '+s1+'return '+v1.replace('K','k')+'; }','{ loan_read(a) { |r| '+s1+'return '+v1.replace('K','k')+'; } }',1))
        X(('lent','after/ok'),B.replace('{ '+s1+'return','{ loan_read(a) { |r| see8(len(array_span(r))) }; '+s1+'return',1))
        X(('operand','bad/leak'),B.replace('continue(k','let w = '+al(f'{s2}return {v2};','z')+'; two(w, if (d) { '+s2+'return '+v2+'; } else { usize(1) }); continue(k',1))
        X(('operand','ok'),B.replace('continue(k','two('+al(f'{s2}return {v2};','z')+', usize(1)); continue(k',1))
    # くり返しの中で確保した物を返す
    if r in('Put','Two','Num',OP):
        mk={'Put':'Put::Full(z)','Two':'Two::B(z)','Num':'Num::Some1(z)',OP:OP+'::Some(z)'}[r]; no={'Put':'Put::Done','Two':'Two::C','Num':'Num::Code(u8(1))',OP:OP+'::None'}[r]; all_=gone+('release_heap(b); ' if 'b' in a else '')
        hit='{ '+s1+'return '+v1.replace('K','k')+'; }'
        X(('new','ok'),B.replace(hit,'{ '+all_+al(f'return {no};',f'return {mk};')+' }',1))
        X(('new','old-lost/bad/leak'),B.replace(hit,'{ '+al(f'{all_}return {no};',f'return {mk};')+' }',1))
        X(('new','fail-lost/bad/leak'),B.replace(hit,'{ '+al(f'return {no};',f'{all_}return {mk};')+' }',1))
        X(('new','lost/bad/leak'),B.replace(hit,'{ '+all_+al(f'return {no};',f'return {no};')+' }',1))
S={k:v for k,v in S.items() if v}
# 途中で返る辺の事実が、次の周や、くり返しの後へ混ざらない
LN='let l = loan_read(a) { |r| len(array_span(r)) };'
def raw(e): return f'loan_read(a) {{ |r| see(read(element(array_span(r), {e}))) }};'
W=lambda h: prog(h,'pos/own')
G='if ({}) {{ release_heap(a); return Pos::At(k); }} else {{ unit }};'
S.update({
'fact/this/ok':W(LN+' loop (k = usize(0)) { '+G.format('l <= k')+raw('k')+' if (k < i) { continue(k + usize(1)); } else { release_heap(a); return Pos::Missing; } }'),
'fact/before/bad/len':W(LN+' loop (k = usize(0)) { '+raw('k')+G.format('l <= k')+' if (k < i) { continue(k + usize(1)); } else { release_heap(a); return Pos::Missing; } }'),
'fact/some/bad/len':W(LN+' loop (k = usize(0)) { if (c) { '+G.format('l <= k')+' unit } else { unit }; '+raw('k')+' if (k < i) { continue(k + usize(1)); } else { release_heap(a); return Pos::Missing; } }'),
'fact/next/bad/len':W(LN+' loop (k = usize(0), p = usize(0)) { '+G.format('l <= k')+raw('p')+' if (k < i) { continue(k + usize(1), k + usize(2)); } else { release_heap(a); return Pos::Missing; } }'),
'fact/next/ok':W(LN+' loop (k = usize(0), p = usize(0)) { '+G.format('l <= k')+raw('p')+' if (k < i) { continue(k + usize(1), k); } else { release_heap(a); return Pos::Missing; } }'),
'fact/reversed/bad/len':W(LN+' loop (k = usize(0)) { '+G.format('k < l')+raw('k')+' if (k < i) { continue(k + usize(1)); } else { release_heap(a); return Pos::Missing; } }'),
'fact/after/ok':W(LN+' let e = loop (k = usize(0)) { '+G.format('l <= k')+' if (k < i) { continue(k + usize(1)); } else { break k; } }; '+raw('e')+' release_heap(a); Pos::Missing'),
'fact/after/bad/len':W(LN+' let e = loop (k = usize(0)) { if (k < i) { '+G.format('l <= k')+' continue(k + usize(1)); } else { break k; } }; '+raw('e')+' release_heap(a); Pos::Missing'),
'fact/outer/bad/len':W(LN+' let e = loop (k = usize(0)) { if (k == m) { '+G.format('l <= i')+' unit } else { unit }; if (k < i) { continue(k + usize(1)); } else { break k; } }; '+raw('i')+' release_heap(a); Pos::Missing'),
'fact/length/bad/len':prog(f'loop (k = usize(0)) {{ if (k == n) {{ release_heap(b); return Two::A(a); }} else {{ unit }}; if (k < i) {{ continue(k + usize(1)); }} else {{ release_heap(a); return Two::B(b); }} }}','two').replace('endtwo(y)','match y { A(q) => { release_heap(q) }, B(q) => { if (i < n) { loan_read(q) { |r| see(read(element(array_span(r), i))) }; unit } else { unit }; release_heap(q) }, C => { unit }, }'),
})
BASE=dict(S)
S={}
for k,t in BASE.items(): S[k]=t.replace('MAIN',' '.join(f'f({r});' for r in owner.RUN+['usize(3), usize(0), usize(4), true, false','usize(3), usize(3), usize(4), false, true'])); S[k+'#nomain']=t.replace('MAIN ','')
LQ='let l = loan_read(q) { |r| len(array_span(r)) }; release_heap(q); '
NUM={'usize':'y','Flag':'match y { Yes => { usize(1) }, No => { usize(2) }, }','Pos':'match y { At(q) => { q }, Missing => { usize(77) }, }','unit':'usize(5)',H:LQ.replace('(q)','(y)')+'l',
'Put':'match y { Done => { usize(50) }, Full(q) => { '+LQ+'l }, }',OP:'match y { None => { usize(50) }, Some(q) => { '+LQ+'l }, }','Two':'match y { A(q) => { '+LQ+'l }, B(q) => { '+LQ+'if (l < usize(100)) { l + usize(100) } else { l } }, C => { usize(50) }, }',
'Bufs':'match y { One(w) => { let Buf { data, used } = w; let q = data; '+LQ+'l }, Both(w) => { let Pair { p, q } = w; release_heap(p); '+LQ+'if (l < usize(100)) { l + usize(100) } else { l } }, Zero => { usize(50) }, }','Num':'match y { Some1(q) => { '+LQ+'l }, Code(k) => { usize(60) }, }'}
def value(K,n):   # 本体1つを、Cから全部の入力で呼んだ値の列
    t=n.split('/triple/')[-1]; name='/'.join(n.split('/')[1:-3 if '/look/' in n else -2]); p,r,_,_,_,_,a,_=T[name]
    A3=(A2+' ' if 'b, ' in a else A()+' ' if 'a' in a else ' ').replace('return unit;','return usize(99);')
    src=BASE[n].split('fn f(')[0]+f'export(c) fn go({AR}) -> usize {{{A3}{"let y = " if r!="unit" else ""}h({a}{AV}); {NUM[r]} }}\n'
    with tempfile.TemporaryDirectory() as d:
        w=lambda f,x: open(f'{d}/{f}','w').write(x); w('i.nl',src)
        w('h.c','#include "u.h"\n#include <stdio.h>\nint main(void){for(int n=0;n<4;n++)for(int m=0;m<5;m++)for(int i=0;i<5;i++)for(int c=0;c<4;c++)printf("%zu ",(size_t)go(n,m,i,c&1,c>>1));return 0;}\n')
        q=subprocess.run([K,'--emit-c-library',d+'/u',d+'/i.nl'],capture_output=True,text=True)
        if q.returncode: return 'emit '+q.stderr[:200]
        q=subprocess.run(f'gcc-14 -std=gnu17 -O1 -w -fsanitize=address,undefined -fno-sanitize-recover=all -I{d} {d}/h.c {d}/u.c -o {d}/x && {d}/x',shell=True,capture_output=True,text=True)
        return q.stdout if q.returncode==0 else 'fail '+q.stderr[:300]
class G2(ownrand.G):   # くり返しの本体が毎周で仕事をし、途中で return / break する
    ks=('i < n',)
    def cond(s): return s.r.choice(['c','d','i < n','n < m']+[f'{k} == m' for k in s.ks]+[f'{k} < n' for k in s.ks])
    def build(s,t,own):
        if t=='Pos': return s.r.choice(['Pos::Missing','Pos::At(n)']+[f'Pos::At({k})' for k in s.ks])
        if t=='Flag': return s.r.choice(['Flag::Yes','Flag::No'])
        return super().build(t,own)
    def look(s,x):
        k=s.r.choice(('i',)+tuple(s.ks)); return f'loan_read({x}) {{ |r| let t = array_span(r); if ({k} < len(t)) {{ see(read(element(t, {k}))) }} else {{ unit }} }}; '
    def loop2(s,K,w,d):   # an expression of type w (None: unit) that takes all of K
        r=s.r; k=f'k{s.nv()[1:]}'; O=(s.or_,s.ob,s.brk,s.ks); s.or_={**s.or_,**K}; s.ob=dict(K); s.brk=w; s.ks=s.ks+(k,)
        own={}; o=''; hs=[x for x in K if K[x]=='H']
        for _ in range(r.randint(1,4)):
            z=r.random(); h=[x for x in own if own[x]=='H']+hs
            if z<.25 and len(own)<2:
                x=s.nv(); y=s.nv(); o+=f'let {x} = match try_heap_array<u8>({r.choice("nm")}) {{ None => {{ {s.tail(own,s.ret,"return") if r.random()<.6 else s.tail(own,w,"break")} }}, Some({y}) => {{ {y} }}, }}; '; own[x]='H'
            elif z<.65: o+=f'if ({s.cond()}) {{ {s.tail(own,s.ret,"return") if r.random()<.7 else s.tail(own,w,"break")} }} else {{ unit }}; '
            elif z<.75 and own: t=r.choice(list(ownrand.T)); x=s.nv(); e=s.build(t,own); o+=f'let {x} = {e}; '; own[x]=t
            elif z<.9 and h: o+=s.look(r.choice(h))
            elif own:
                x=r.choice(list(own)); q={x:own.pop(x)}; O2=(s.or_,s.ob); s.or_={**s.or_,**own}; s.ob={**s.ob,**own}; w2=r.choice([None,'Put','Two','Opt']); u=s.arms(q,w2,min(d,1),'',True); s.or_,s.ob=O2
                if w2: y=s.nv(); own[y]=w2; o+=f'let {y} = {u}; '
                else: o+=u+'; '
        rel=''.join(s.end(x,t)+'; ' for x,t in own.items())
        if r.random()<.5: o+=rel; own={}; rel=''
        o+=f'if ({k} < i) {{ {rel}continue({k} + usize(1)); }} else {{ {s.tail(own,w,"break") if r.random()<.75 else s.tail(own,s.ret,"return")} }}'
        s.or_,s.ob,s.brk,s.ks=O
        return f'loop ({k} = usize(0)) {{ {o} }}'
    def prog(s):
        r=s.r; t=r.choice(list(ownrand.T)); s.ks=(); s.h=None; n=ownrand.TN.get(t,t); ret=r.choice([t,t,t,'Pos','Flag','N',None]); s.ret=ret; s.brk=None
        rn={'N':'usize',None:'unit'}.get(ret,ownrand.TN.get(ret,ret)); own={'s':t}; b=''
        if r.random()<.4: b=f'let a0 = match try_heap_array<u8>(n) {{ None => {{ {s.tail(own,ret,"return")} }}, Some(q0) => {{ q0 }}, }}; '; own['a0']='H'
        for _ in range(r.choice([1,1,1,2])):
            K=dict(r.sample(list(own.items()),r.randint(0,len(own))))
            for x in K: del own[x]
            keep=s.or_; s.or_={**s.or_,**own}; w=r.choice([None,'Put','Two','Num','Opt','Pos','Flag']); e=s.loop2(K,w,2); s.or_=keep; y=s.nv()
            b+=(f'let {y} = {e}; ' if w else e+'; ')
            if w in ownrand.T: own[y]=w
        b+=s.block(own,ret,1); s.ret=None
        a={'a':'H'}; e=s.build(t,a); y=s.nv(); f=A()+f' '+('' if ret is None else 'let z = ')+f'h({e}, {AV}); '
        if ret in ownrand.T: a['z']=ret
        return f'fn h(s: {n}, {AR}) -> {rn} {{ {b} }}\nfn f({AR}) -> unit {{{f}{s.tail(a,None)} }}\n'
def one(seed):
    r=random.Random(seed); t=G2(r).prog(); w=seed%3
    for _ in range(w):
        for _ in range(9):
            u=ownrand.hurt(r,t)
            if u!=t: break
        t=u
    return t,w
def sim(t):
    try: return ownsim.judge(t)
    except (KeyError,AssertionError,IndexError,TypeError,AttributeError) as e: return {'odd '+repr(e)[:80]}
if __name__=='__main__':
    V='-v' in sys.argv; K=[a for a in sys.argv[1:] if a[0]!='-']
    if '--dump' in sys.argv: print(S[sys.argv[-1]]); sys.exit()
    if '--check' in sys.argv:
        c=0
        for k,t in BASE.items():
            r=sim(t.replace('MAIN ','')); w=k.split('/')[-1]; c+=1
            if ('/ok' in k)==bool(r) or r and '/bad' in k and not (w in r or {'twice':'after'}.get(w) in r): print('??',k,r)
        print(c,'cases'); sys.exit()
    if '--value' in sys.argv:
        G=collections.defaultdict(dict)
        for n in BASE:
            if n.startswith('triple/') and chk(K[0],BASE[n].replace('MAIN ',''))=='OK': x=n.replace('/look/','/').split('/'); G['/'.join(x[1:-2])][n]=value(K[0],n)
        for g,v in G.items():
            z=collections.Counter(v.values()); bad=len(z)>1 or not next(iter(z))[:1].isdigit(); print('!!!' if bad else '   ',g,len(v),'forms,',len(z),'values',list(z)[:2] if bad else '')
        sys.exit()
    if '--rand' in sys.argv:
        a,b=int(K[0]),int(K[1]); c={k:collections.Counter() for k in K[2:]}
        for i in range(a,b):
            t,w=one(i); s=None
            for k in K[2:]:
                q=chk(k,DD+t+'fn main() -> unit { unit }\n')
                if q=='OK' or w==0: s=sim(DD+t) if s is None else s
                c[k]['whole' if w==0 else 'hurt','ok' if q=='OK' else q if w==0 else 'refused']+=1
                if q=='CRASH' or q=='OK' and s: print('!!!',k,i,q,s,t)
                if w==0 and s: print('gen',i,s)
                if w==0 and q!='OK' and os.environ.get('PRINT'): print(' x ',i,q,t)
        for k in c: print(a,b,k,dict(c[k]))
        sys.exit()
    for k in K:
        c=collections.Counter(); F=collections.Counter()
        for n,t in S.items():
            r=chk(k,t); ok='/ok' in n; c['ok' if ok else 'bad',r=='OK']+=1; m='!!!' if r=='CRASH' or r=='OK' and not ok else ' x ' if ok and r!='OK' else '   '
            if ok and '#' not in n: F[(n.split('/')[-2] if '/look/' not in n else n.split('/')[-3]) if n.startswith('triple') else n.split('/')[0],r]+=1
            if ok and r=='OK' and '--run' in sys.argv and '#' not in n:
                q=owner.run(k,t); c[q[:12]]+=1; m='   ' if q=='ran' else '!!!'; r=q
            if m=='!!!' or V: print(m,n,r)
        print(k,len(S),dict(c)); print('   正しい例の内訳',dict(F))
