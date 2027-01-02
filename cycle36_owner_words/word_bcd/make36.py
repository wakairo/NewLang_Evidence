"""語B：受け取った確保に新しい根を作って返す関数の表。正解は c の真偽の2通りを Python でまねて付ける。
作る所：根2つ×Domain 1つか2つ、結果の入れ替え、中身（数と link）、後で替える、作り直す、腕、早い return、2段の呼出し、終える前の根。
呼ぶ側：中身で番号、link が None か、書く、前の根を読む、終え方（正しい組、根と確保の取違え、Domain の取違え、終え残し）。
usage: make36.py 種 本数 基準 候補 [本体なし…]     make36.py show 種"""
import sys,random,subprocess,re,collections,os
from concurrent.futures import ThreadPoolExecutor
OP='Option<ptr<N>>'
H=f'''struct N {{ k: u8, next: {OP} }}
struct Two {{ r: ptr<N>, q: ptr<N>, a: Allocation, b: Allocation, d: LifetimeDomain, f: LifetimeDomain, n: u8 }}
'''
def at(v,i): return f'let t{i} = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(4) }}; let z{i} = loan_read(t{i}) {{ |s| read(element(array_span(s), usize({v}))) }}; '
def gen(seed):
    R=random.Random(seed); ch=R.choice
    sh=ch(['straight']*4+['arms','early','wrap','old'])      # 関数の形
    dom=ch([(0,0),(0,1),(1,0),(1,1)]); swp=[R.random()<.3 for _ in range(3)]
    K=[ch(['u8(1)','u8(9)','v','w','m']) for _ in 'xy']; K2=[ch(['u8(2)','u8(9)','v']) for _ in 'xy'] if sh in('arms','early') else K
    link=ch(['None']*5+['Some(p)','write q','write self']); link2=ch([link,link,'None','write q']) if sh in('arms','early') else link
    post=ch(['none']*4+['k9','kv','remake','ro','num']); v=ch([0,3,9]); wv=ch([2,9])
    src='hg' if R.random()<.3 else 'gh'      # p を h に作る
    def make(K,link):
        o='let m = if (c) { v } else { w }; ' if 'm' in K else ''
        o+=''.join(f'let d{i} = lifetime_domain(); ' for i in(0,1))
        o+='let OneBacking { allocation: aa, raw: xa } = g; let OneBacking { allocation: ab, raw: xb } = h; let sg = into_slot<N>(xa); let sh = into_slot<N>(xb); '
        ini=lambda nm,s,d,k,l:f'let {nm} = loan_read(d{d}) {{ |t| initialize({s}, N {{ k: {k}, next: {OP}::{l} }}, t) }}; '
        o+=ini('p','s'+src[0],dom[0],K[0],'None')+ini('q','s'+src[1],dom[1],K[1],'Some(p)' if link=='Some(p)' else 'None')
        wr=lambda nm,d,t,i:f'loan_read(d{d}) {{ |t| let w{i} = ref_from_ptr(write, {nm}, t); store(w{i}@{t}) }}; '
        if link.startswith('write'): o+=wr('p',dom[0],f'next, {OP}::Some({"q" if link[-1]=="q" else "p"})',1)
        n='u8(1)'; P='p'
        if post=='k9': o+=wr('p',dom[0],'k, u8(9)',2)
        if post=='kv': o+=wr('p',dom[0],'k, v',2)
        if post=='remake': o+=f'let ep = loan_exclusive_read(d{dom[0]}) {{ |w| destroy(p, w) }}; '+ini('p2','ep',dom[0],'u8(3)','None'); P='p2'
        if post=='ro': o+=f'let pr = loan_read(d{dom[0]}) {{ |t| let w3 = ref_from_ptr(read, p, t); ptr_from_ref(w3) }}; '; P='pr'
        if post=='num': n='v'
        r,q=(P,'q') if not swp[0] else ('q',P); a,b=('aa','ab') if not swp[1] else ('ab','aa'); d,f=('d0','d1') if not swp[2] else ('d1','d0')
        return o+f'Two {{ r: {r}, q: {q}, a: {a}, b: {b}, d: {d}, f: {f}, n: {n} }}'
    A=make(K,link); B=make(K2,link2); sig='(g: OneBacking, h: OneBacking, v: u8, w: u8, c: bool) -> Two'
    if sh=='old':                      # 前の根を終えて、同じ確保に作る
        F=f'fn mk{sig} {{ {A} }}\nfn f(o: Two, v: u8) -> Two {{ let Two {{ r, q, a, b, d, f, n }} = o; '
        dr,df=(('d','f') if not swp[2] else ('f','d')); D=lambda i:dr if i==0 else df
        newd=R.random()<.5 and dom[0]!=dom[1]; pd=D(dom[1] if swp[0] else dom[0])
        F+=f'let e = loan_exclusive_read({pd}) {{ |w| destroy(r, w) }}; '
        if newd: F+=f'finalize_domain({pd}); let nd = lifetime_domain(); '
        u='nd' if newd else pd
        F+=f'let m = loan_read({u}) {{ |t| initialize(e, N {{ k: v, next: {OP}::None }}, t) }}; Two {{ r: m, q: q, a: a, b: b, d: {u if pd=="d" else "d"}, f: {u if pd=="f" else "f"}, n: n }} }}\n'
        call='f(mk(g, h, vv, ww, c), vv)'
    else:
        body={'straight':A,'wrap':A,'arms':f'if (c) {{ {A} }} else {{ {B} }}','early':f'if (c) {{ {A[:A.rindex("Two {")]}return {A[A.rindex("Two {"):]}; }} else {{ unit }}; {B}'}[sh]
        F=f'fn f{sig} {{ {body} }}\n'; call='f(g, h, vv, ww, c)'
        if sh=='wrap': F+=f'fn f2{sig} {{ f({"h, g" if swp[1] else "g, h"}, v, w, c) }}\n'; call='f2(g, h, vv, ww, c)'
    # まねる
    def world(c):
        k,l=(K2,link2) if sh in('arms','early') and not c else (K,link)
        val=lambda e:{'v':v,'w':wv,'m':v if c else wv}.get(e) if e in'vwm' else int(e[3:-1])
        p=dict(k=val(k[0]),next=None,al='a'+('a' if src[0]=='g' else 'b'),dom=dom[0],ro=False,name='p'); q=dict(k=val(k[1]),next='p' if l=='Some(p)' else None,al='a'+('a' if src[1]=='g' else 'b'),dom=dom[1],ro=False,name='q')
        if l.startswith('write'): p['next']='q' if l[-1]=='q' else 'p'
        n=1
        if post=='k9': p['k']=9
        if post=='kv': p['k']=v
        if post=='num': n=v
        stale=False
        if post=='remake': p.update(k=3,next=None); stale=q['next']=='p'
        if post=='ro': p['ro']=True
        if stale: q['next']='dead'
        r,s=(p,q) if not swp[0] else (q,p); a,b=('aa','ab') if not swp[1] else ('ab','aa'); d,f=(0,1) if not swp[2] else (1,0)
        if sh=='old':
            if s['next']==r['name'] : s['next']='dead'
            r.update(k=v,next=None,ro=False)
            if newd: r['dom']=r['dom']
        return dict(r=r,q=s,a=a,b=b,d=d,f=f,n=n)
    W=[world(c) for c in(True,False)]; ok=True; same=all(W[0][x]==W[1][x] for x in'abdf')
    # 呼ぶ側
    use=''; un=R.sample(['rk','qk','rnext','qnext','rw','qw','n'],ch([0,1,1,2]))
    for i,u in enumerate(un):
        x=u[0]; D={0:'d',1:'f'}
        if u=='n': use+=at('n',i); ok&=all(w['n']<4 for w in W); continue
        g_='d' if W[0][x]['dom']==W[0]['d'] else 'f'
        if R.random()<.08: g_='f' if g_=='d' else 'd'; ok=False
        op=lambda how,t:f'loan_read({g_}) {{ |t| let y{i} = ref_from_ptr({how}, {x}, t); {t} }}'
        if u[1:]=='k': use+=f'let k{i} = {op("read",f"read(y{i}@k)")}; '+at(f'k{i}',i); ok&=all(w[x]['k']<4 for w in W)
        elif u[1:]=='next':
            side=R.random()<.7; use+=f'let l{i} = {op("read",f"read(y{i}@next)")}; let j{i} = match l{i} {{ None => {{ {"u8(1)" if side else "u8(9)"} }}, Some(u) => {{ {"u8(9)" if side else "u8(1)"} }}, }}; '+at(f'j{i}',i)
            ok&=all((w[x]['next'] is None)==side for w in W)
        else: use+=op('write',f'store(y{i}@k, u8(1))')+'; '; ok&=all(not w[x]['ro'] for w in W); [w[x].update(k=1) for w in W]
    w=W[0]; dn=lambda x:'d' if w[x]['dom']==w['d'] else 'f'; al=lambda x:'a' if w[x]['al']==w['a'] else 'b'
    dr_,dq,ar,aq=dn('r'),dn('q'),al('r'),al('q')
    wrong=ch(['']*9+['alloc','domain','left'])
    if wrong=='alloc': ar,aq=aq,ar; ok=False
    if wrong=='domain': dr_='f' if dr_=='d' else 'd'; ok=False
    use+=f'let er = loan_exclusive_read({dr_}) {{ |w| destroy(r, w) }}; '
    if wrong=='left': use+=f'finalize_domain({dq}); '+f'let eq = loan_exclusive_read({dq}) {{ |w| destroy(q, w) }}; '; ok=False
    else: use+=f'let eq = loan_exclusive_read({dq}) {{ |w| destroy(q, w) }}; '
    use+=f'deallocate({ar}, erase_slot<N>(er)); deallocate({aq}, erase_slot<N>(eq)); finalize_domain(d); finalize_domain(f)'
    main=f'''fn use_it(g: OneBacking, h: OneBacking, c: bool) -> unit {{ let vv = u8({v}); let ww = u8({wv}); let o = {call}; let Two {{ r, q, a, b, d, f, n }} = o; {use} }}
fn main() -> unit {{ match try_allocate_one<N>() {{ None => {{ unit }}, Some(g) => {{ match try_allocate_one<N>() {{ None => {{ let OneBacking {{ allocation, raw }} = g; deallocate(allocation, raw) }}, Some(h) => {{ use_it(g, h, true) }}, }} }}, }} }}
'''
    if sh=='wrap' and swp[1]:          # f2 は g と h を入れ替えて渡す：確保の名前が入れ替わるだけ
        pass
    return ok,H+F+main,(sh,post,link,wrong or '-',tuple(un))
def run(a):
    b,t,i=a; f=f'/tmp/mk36/{os.getpid()}_{i}.nl'; open(f,'w').write(t)
    p=subprocess.run([b,'--check',f],capture_output=True,text=True); os.unlink(f)
    m=re.search(r'\[([A-Z0-9-]+)\]',p.stderr); return 'ok' if not p.returncode else m.group(1) if m else p.stderr[:80]
if __name__=='__main__':
    os.makedirs('/tmp/mk36',exist_ok=True)
    if sys.argv[1]=='show': ok,t,x=gen(int(sys.argv[2])); print('//',ok,x); print(t); sys.exit()
    s,n=int(sys.argv[1]),int(sys.argv[2]); B=sys.argv[3:]; C=collections.Counter(); ex=collections.defaultdict(list)
    def one(i):
        ok,t,x=gen(s+i); return s+i,ok,x,[run((b,t,f'{i}_{j}')) for j,b in enumerate(B)]
    with ThreadPoolExecutor(4) as e:
        for i,ok,x,r in e.map(one,range(n)):
            for j,a in enumerate(r):
                k=('良' if ok else '悪',j,'ok' if a=='ok' else '断る'); C[k]+=1
                if a=='ok' and not ok: ex['!!! 誤受理',j].append(i)
                if j and (a=='ok')!=(r[0]=='ok'): ex[('失う良' if ok else '止まる悪') if a!='ok' else '基準より通る',j].append((i,a,r[0]))
                if not j and ok and a!='ok': ex['基準が良を断る',a].append((i,x))
    for k,v in sorted(C.items(),key=str): print(*k,v)
    for k,v in ex.items(): print(*k,len(v),v[:4])
