"""くり返しの中からreturnする関数が、渡された持ち主を終わらせる、返す、両方する、の乱数（PR 2618 の end_returned_owners）。
python3 retfuzz.py newlangc 種 本数 [基準]。受理した物はCにして、ASanと漏れの検査つきで動かす。!!! は壊れた物"""
import sys,random,re,subprocess,tempfile,pathlib,collections
from concurrent.futures import ProcessPoolExecutor
T0='''struct P { x: usize, y: u8 }
struct K { d: LifetimeDomain, a: Allocation }
struct L { d: LifetimeDomain, s: Storage, a: Allocation }
'''
def rd(d,p,z): return f'let {z} = loan_read({d}) {{ |s| let r = ref_from_ptr(read, {p}, s); read(r@x) }};'
def ds(d,p,v): return f'let {v} = loan_exclusive_read({d}) {{ |w| destroy({p}, w) }};'
def gen(seed):
    r=random.Random(seed); t=T0; two=r.random()<.35; c=[0]
    def n(q): c[0]+=1; return f'{q}{c[0]}'
    P='n: usize, d: LifetimeDomain, p: ptr<P>, a: Allocation'+(', e: LifetimeDomain, q: ptr<P>, b: Allocation' if two else '')
    sumret=r.random()<.6; dead=r.random()<.4; W='L' if dead else 'K'
    def full(d,p,a,bad):
        v=n('v'); L=[ds(d,p,v),f'finalize_domain({d});',f'deallocate({a}, erase_slot<P>({v}));']
        if bad: L.pop(r.randrange(3))
        return ' '.join(L)
    def exit_():
        bad=r.random()<.1; s=''
        if r.random()<.4: s+=rd('d','p',n('z'))+' '
        if two: s+=full('e','q','b',r.random()<.06)+' '
        if not sumret: s+=full('d','p','a',bad); return s+f' return {r.choice(["i","n"])};'
        k=r.random(); v=n('v')
        if dead: return s+(ds('d','p',v)+f' return L {{ d: d, s: erase_slot<P>({v}), a: a }};' if not bad else 'return i;')
        if k<.6: return s+'return K { d: d, a: a };'
        # 壊して作り直して返す（古いptrは使えない）
        q=n('q'); return s+ds('d','p',v)+f' let {q} = loan_read(d) {{ |w| initialize({v}, P {{ x: i, y: u8(1) }}, w) }}; return K {{ d: d, a: a }};'
    body=r.choice(['loop (i = usize(0)) {{ if (i < n) {{ {A} continue(i + usize(1)); }} else {{ {E1} }} }}',
      'loop (i = usize(0)) {{ if (i == n) {{ {E1} }} else {{ if (i < usize(3)) {{ {A} continue(i + usize(1)); }} else {{ {E2} }} }} }}',
      'loop (i = usize(0)) {{ {A} if (i == n) {{ {E1} }} else {{ unit }}; if (i > usize(2)) {{ {E2} }} else {{ unit }}; continue(i + usize(1)); }}',
      'let i = usize(1); if (n == usize(0)) {{ {E1} }} else {{ unit }}; loop (i = usize(0)) {{ {A} if (i > usize(2)) {{ {E2} }} else {{ unit }}; continue(i + usize(1)); }}'])
    A=rd('d','p',n('z')) if r.random()<.4 else ''
    t+=f'fn f({P}) -> {W if sumret else "usize"} {{ '+body.format(A=A,E1=exit_(),E2=exit_())+' }\n'
    other=r.random()<.3; g='f'
    if other:                                            # 間に1つはさむ
        call='f(n, d, p, a'+(', e, q, b' if two else '')+')'; pre=rd('d','p','z0') if r.random()<.5 else ''; post=''
        if r.random()<.12: post=rd('d','p','z9')
        t+=f'fn g({P}) -> {W if sumret else "usize"} {{ {pre} let w = {call}; {post} w }}\n'; g='g'
    def mk(d,p,a,k): return f'let OneBacking {{ allocation: {a}, raw: r{k} }} = g{k}; let e{k} = into_slot<P>(r{k}); let {d} = lifetime_domain(); let {p} = loan_read({d}) {{ |w| initialize(e{k}, P {{ x: n, y: u8(6) }}, w) }};'
    use=''; stale=r.random()
    call=f'{g}(n, d, p, a'+(', e, q, b' if two else '')+')'
    if sumret:
        if dead: use='let L { d: h, s: s1, a: b1 } = w; '+(rd('h','p','z3') if r.random()<.15 else '')+' finalize_domain(h); deallocate(b1, s1);'
        else: use='let K { d: h, a: b1 } = w; '+(rd('h','p','z1') if r.random()<.5 else '')+' '+(rd('h','q','z2') if two and r.random()<.15 else '')+ds('h','p','v1')+' finalize_domain(h); deallocate(b1, erase_slot<P>(v1));'
    elif stale<.12: use=rd('d','p','z5')
    elif stale<.24: use='let o = lifetime_domain(); '+rd('o','p','z5')+' finalize_domain(o);'
    elif stale<.3: use=full('d','p','a',False)
    inner=f'{mk("d","p","a",1)} %s let w = {call}; {use} n'
    if two: inner=inner%(f'match try_allocate_one<P>() {{ None => {{ {full("d","p","a",False)} usize(0) }}, Some(g2) => {{ {mk("e","q","b",2)}',)+' }, }'
    else: inner=inner%''
    lp=r.random()<.3
    t+=f'export(c) fn go(n: usize) -> usize {{ match try_allocate_one<P>() {{ None => {{ usize(0) }}, Some(g1) => {{ {inner} }}, }} }}\n'
    return t
MAIN='#include "x.h"\nint main(void){for(size_t i=0;i<7;i++){volatile size_t r=go(i);(void)r;}return 0;}'
def one(j):
    K,base,seed=j; t=gen(seed); d=pathlib.Path(tempfile.mkdtemp()); (d/'a.nl').write_text(t)
    q=subprocess.run([K,'--check',d/'a.nl'],capture_output=True,text=True); m=re.search(r'error\((\w+)\)\[([^\]]+)\]',q.stderr); o='受理'; z=None
    if q.returncode: o=f'断る {m[2]}' if m else f'異常 {q.returncode} {q.stderr[:100]}'
    if m and m[1] not in('precision','semantic','unsupported'): o=f'異常（{m[1]}） {m[2]}'
    if base: z=subprocess.run([base,'--check',d/'a.nl'],capture_output=True).returncode
    if not q.returncode:
        c=subprocess.run([K,'--emit-c-library',d/'x',d/'a.nl'],capture_output=True,text=True); (d/'m.c').write_text(MAIN)
        if c.returncode: o='!! Cにならない '+c.stderr[:200]
        else:
            c=subprocess.run(['gcc-14','-std=gnu17','-w','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all',d/'m.c',d/'x.c','-o',d/'m'],capture_output=True,text=True)
            if c.returncode: o='!! 組めない '+c.stderr[:200]
            else:
                c=subprocess.run([d/'m'],capture_output=True,text=True,timeout=60)
                if c.returncode: o='!!! 壊れる '+(re.search(r'(ERROR|SUMMARY)[^\n]*|runtime error[^\n]*',c.stderr) or [c.stderr[:100]])[0][:160]
    subprocess.run(['rm','-rf',d]); return seed,o,z,t
if __name__=='__main__':
    K,s,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); base=sys.argv[4] if len(sys.argv)>4 else None; c=collections.Counter(); g={}
    with ProcessPoolExecutor(4) as ex:
        for seed,o,z,t in ex.map(one,[(K,base,s+i) for i in range(n)],chunksize=10):
            k=o if o[0]!='!' else o[:12]; c[k]+=1
            if base: c['基準も通す']+=z==0; c['基準だけ通す']+=z==0 and o.startswith('断る')
            if (o[0] in '!異' or len(sys.argv)>5 and sys.argv[5] in o) and g.setdefault(k,0)<2: g[k]+=1; print(seed,o); print(t)
    for k,v in c.most_common(30): print(v,k)
