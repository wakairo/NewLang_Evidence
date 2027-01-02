"""外のDomain x を使う積 T { y, a, k } を、くり返しで組み直す・取り替える形（PR 2692 `2dfec788`）。前の ptr の写しと、x が治めるほかの根を、周の中と出口の後で使う。
usage: outer35.py [-v] newlangc…"""
import sys,collections
from concurrent.futures import ThreadPoolExecutor
import run
H='struct L { v: u8, next: Option<ptr<L>> }\nstruct T { y: ptr<L>, a: Allocation, k: usize }\n'
def alloc(n,body,none,nx='Option<ptr<L>>::None'): return f'match try_allocate_one<L>() {{ None => {{ {none} }}, Some(g{n}) => {{ let OneBacking {{ allocation: a{n}, raw: w{n} }} = g{n}; let s{n} = into_slot<L>(w{n}); let y{n} = loan_read(x) {{ |q| initialize(s{n}, L {{ v: u8(1), next: {nx} }}, q) }}; {body} }}, }}'
end=lambda y,a,n:f'let e{n} = loan_exclusive_read(x) {{ |q| destroy({y}, q) }}; deallocate({a}, erase_slot<L>(e{n})); '
rd=lambda p,z:f'let {z} = loan_read(x) {{ |q| let w = ref_from_ptr(read, {p}, q); read(w@v) }}; '
wr=lambda p,v:f'loan_read(x) {{ |q| let w = ref_from_ptr(write, {p}, q); store(w@v, u8({v})) }}; '
ix=lambda k,z:f'let m{z} = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(0) }}; let {z} = loan_read(m{z}) {{ |q| read(element(array_span(q), usize({k}))) }}; '
lk=lambda z:f'let {z} = loan_read(x) {{ |q| let w = ref_from_ptr(read, y2, q); match read(w@next) {{ None => {{ u8(0) }}, Some(l) => {{ let c = ref_from_ptr(read, l, q); read(c@v) }}, }} }}; '
def cases():
    A='let T { y: y1, a: a1, k: k1 } = t; '; RE='T { y: y1, a: a1, k: usize(9) }'
    for nest in(0,1):
        # 変え方：同じ持ち主の組み直し／腕で片方だけ／取り替え（前を終える）
        for how in('組み直し','腕で組み直し','取り替え'):
            for par in('','写しを運ぶ','写しを新しくする'):
                for use,same,repl in(   # 名前、(組み直しで良いか, 取り替えで良いか)
                    ('出口の後、くり返しの前の写しで読む',1,0),('出口の後、前の写しで書いて、本体の数に頼る',0,0),('周の中、前の写しで読む',1,0),('周の中、前の写しで書いて、次の周で本体の数に頼る',0,0),
                    ('出口の後、ほかの根を読む',1,1),('ほかの根を終え忘れる',0,0),('周の中で、ほかの根を終える',0,0),('ほかの根を2度終える',0,0),('ほかの根のリンクで、本体を読む',1,0),('周の中、ほかの根のリンクで、本体を読む',1,0),('前の写しで終える',1,0),('前の写しと本体で2度終える',0,0),('本体の数に頼る',1,1),
                    ('運んだ写しで、次の周に読む',1,None),('運んだ写しで、出口の後に読む',1,None)):
                    carried='運んだ' in use
                    if carried!=bool(par) : continue
                    if carried and par=='写しを新しくする' and how!='取り替え': continue
                    ok=same if how!='取り替え' else (repl if repl is not None else int(par=='写しを新しくする'))
                    inloop='';post='';o2='y2, a2'; E2=end('y2','a2',2)
                    if use.startswith('出口の後、くり返しの前'): post=rd('y0','z')
                    elif use.startswith('出口の後、前の写しで書'): post=wr('y0',9)+'let yr = r@y; '+rd('yr','z0')+ix('z0','z')
                    elif use=='周の中、前の写しで読む': inloop=rd('y0','c0')
                    elif use.startswith('周の中、前の写しで書'): inloop='let yt = t@y; '+rd('yt','c0')+ix('c0','c1')+wr('y0',9)
                    elif use.endswith('ほかの根を読む'): post=rd('y2','z')
                    elif use=='ほかの根を終え忘れる': E2=''
                    elif use.startswith('周の中で、ほかの根を終'): inloop=end('y2','a2',6); E2=''
                    elif use=='ほかの根を2度終える': E2+=end('y2','a2',7)
                    elif use=='ほかの根のリンクで、本体を読む': post=lk('z')
                    elif use.startswith('周の中、ほかの根のリンク'): inloop=lk('c0')
                    elif use=='本体の数に頼る': post='let yr = r@y; '+rd('yr','z0')+ix('z0','z')
                    elif use.endswith('次の周に読む'): inloop=rd('p','c0')
                    elif carried: post=rd('rp','z')
                    fin='let T { y: y8, a: a8, k: k8 } = r; '+(end('y8','a8',8) if '終える' not in use or '前の写し' not in use else end('y0','a8',8) if use=='前の写しで終える' else end('y0','a8',8)+end('y8','a8',9))
                    P=', p = y0' if par else ''
                    def cont(o,newp): return f'continue({o}, i + u8(1)'+((', '+newp) if par else '')+');'
                    stop='break t;'
                    if how=='組み直し': st=A+cont(RE,'p')
                    elif how=='腕で組み直し': st=f'let u = if (c) {{ {A}{RE} }} else {{ t }}; '+cont('u','p')
                    else: st=alloc(5,A+end('y1','a1',1)+cont('T { y: y5, a: a5, k: usize(9) }','y5' if par=='写しを新しくする' else 'p'),'break t;')
                    lp=f'loop (t = o, i = u8(0){P}) {{ {inloop}if (i < u8(2)) {{ {st} }} else {{ {stop} }} }}'
                    if nest: lp=f'loop (t0 = o, j = u8(0)) {{ if (j < u8(2)) {{ let n0 = {lp.replace("t = o","t = t0").replace("p = y0","p = y9")}; continue(n0, j + u8(1)); }} else {{ break t0; }} }}'.replace('let n0 =','let y9 = t0@y; let n0 =')
                    if carried and '出口' in use:
                        if nest: continue
                        lp=lp.replace('break t;','break R { t: t, p: p };'); head='struct R { t: T, p: ptr<L> }\n'; get=f'let R {{ t: r, p: rp }} = {lp}; '
                    else: head=''; get=f'let r = {lp}; '
                    if nest and how=='取り替え' and carried and par=='写しを運ぶ': pass
                    b=f'let o = T {{ y: y0, a: a0, k: usize(1) }}; {get}{post}{fin}{E2}finalize_domain(x); '+('z' if 'let z =' in post else 'u8(1)')
                    t=H+head+f'export(c) fn go(c: bool, d: bool) -> u8 {{ let x = lifetime_domain(); '+alloc(0,alloc(2,b,end('y0','a0',0)+'finalize_domain(x); u8(0)','Option<ptr<L>>::Some(y0)'),'finalize_domain(x); u8(0)')+' }\nfn main() -> unit { unit }\n'
                    yield (('入れ子','1段')[not nest],how,par,use),ok,t
if __name__=='__main__':
    V='-v' in sys.argv; C=list(cases())
    for k in [a for a in sys.argv[1:] if a!='-v']:
        with ThreadPoolExecutor(4) as e: R=list(e.map(lambda x:run.run(k,x[2]),C))
        n=collections.Counter(); bad=0
        for (nm,ok,t),(q,l,g,r) in zip(C,R):
            n[('良' if ok else '悪')+('受理' if q==0 else '断る')]+=1; f=(not ok and q==0) or r not in('','動いた') or (q==0)!=(l==0); bad+=f
            if f: print('!!!',nm,ok,q,l,g,r[:60].replace('\n',' '))
            elif V or ok and q: print('  ','良' if ok else '悪',nm,g)
        print(k,len(C),dict(n),'疑い',bad)
