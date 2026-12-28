"""受け取った HeapArray を、くり返しの中から返す（PR 2624）。2つのうちどちらを返すか、返す前に中身を書くか、長さが違うかを混ぜる。
呼ぶ側は、長さ（範囲の外の読み）と中身（0の割り算）に頼る。python3 heapret.py newlangc 種 本数 [基準]。受理した物を ASan と UBSan で動かす"""
import sys,random,subprocess,tempfile,os,collections
from concurrent.futures import ProcessPoolExecutor
U=lambda n:f'usize({n})'
def gen(seed):
    r=random.Random(seed); c=[0]
    def n(p): c[0]+=1; return f'{p}_{c[0]}'
    L=(4,r.choice([2,2,4])); fix=r.choice('hk'); two=r.random()<.75
    if not two: fix='h'
    def wr(x):
        q=r.random(); i=r.choice([0,1,1,3])
        if q<.6: return f'loan_write({x}) {{ |z| let o = array_span(z); if ({U(i)} < len(o)) {{ store(element(o, {U(i)}), {r.choice(["m","n",U(0),U(1)])}); unit }} else {{ unit }} }}; '
        if q<.8: return f'let {n("v")} = loan_read({x}) {{ |z| len(array_span(z)) }}; '
        return ''
    def ex():
        x=fix if r.random()<.85 or not two else ('k' if fix=='h' else 'h'); y='k' if x=='h' else 'h'; s=wr(x) if r.random()<.35 else ''
        if two: s+=f'release_heap({y}); ' if r.random()<.97 else ''
        if r.random()<.03: s+=f'release_heap({x}); '
        return s+f'return {x};'
    A=wr(r.choice('hk') if two else 'h') if r.random()<.4 else ''
    b=r.choice(['loop (i = usize(0)) {{ if (i < n) {{ if (i > usize(4)) {{ {E1} }} else {{ {A} continue(i + usize(1)); }} }} else {{ {E2} }} }}',
      'loop (i = usize(0)) {{ {A} if (i == n) {{ {E1} }} else {{ unit }}; if (i > usize(2)) {{ {E2} }} else {{ unit }}; continue(i + usize(1)); }}',
      'if (n == usize(0)) {{ {E1} }} else {{ unit }}; loop (i = usize(0)) {{ {A} if (i > usize(2)) {{ {E2} }} else {{ unit }}; continue(i + usize(1)); }}',
      'loop (i = usize(0)) {{ {A} if (i < usize(3)) {{ continue(i + usize(1)); }} else {{ if (n > m) {{ {E1} }} else {{ {E2} }} }} }}'])
    P='h: HeapArray<usize>, '+('k: HeapArray<usize>, ' if two else '')+'n: usize, m: usize'; a='h, '+('k, ' if two else '')+'n, m'
    t=f'fn f({P}) -> HeapArray<usize> {{ '+b.format(A=A,E1=ex(),E2=ex())+' }\n'; g='f'
    if r.random()<.35: t+=f'fn g({P}) -> HeapArray<usize> {{ let w = f({a}); w }}\n'; g='g'
    init=lambda x,l: f'loan_write({x}) {{ |z| let o = array_span(z); '+' '.join(f'store(element(o, {U(i)}), {r.choice([U(1),U(5),"n"])});' for i in range(l))+' unit }; '
    i=r.choice([0,1,3,3]); use=r.choice([f'read(element(o, {U(i)}))',f'usize(100) / read(element(o, {U(i)}))',f'{{ let e = read(element(o, {U(min(i,1))})); if (e != usize(0)) {{ usize(100) / e }} else {{ usize(0) }} }}',f'if (len(o) > {U(i)}) {{ read(element(o, {U(i)})) }} else {{ usize(0) }}',f'usize(100) / {{ len(o) - usize({r.choice([1,2,3])}) }}'])
    call=f'let w = {g}({a}); let x = loan_read(w) {{ |z| let o = array_span(z); {use} }}; release_heap(w); x'
    if r.random()<.04: call=call.replace('; x','; release_heap(h); x')
    if two: body=init('h',L[0])+f'match try_heap_array<usize>({U(L[1])}) {{ None => {{ release_heap(h); usize(0) }}, Some(k) => {{ {init("k",L[1])}{call} }}, }}'
    else: body=init('h',L[0])+call
    return t+f'export(c) fn go(n: usize, m: usize) -> usize {{ match try_heap_array<usize>({U(L[0])}) {{ None => {{ usize(0) }}, Some(h) => {{ {body} }}, }} }}\n'
M='#include "x.h"\nint main(void){for(size_t i=0;i<8;i++)for(size_t j=0;j<6;j++){volatile size_t r=go(i,j);(void)r;}return 0;}'
def one(j):
    s,K=j; t=gen(s); D=tempfile.mkdtemp(prefix='hr'); f=D+'/a.nl'; open(f,'w').write(t); q=[subprocess.run([k,'--check',f],capture_output=True,text=True) for k in K]; o='受理'
    if q[0].returncode: e=q[0].stderr; o='断る '+(e.split('error')[-1].split('[')[1].split(']')[0] if 'error' in e else e[:80])
    else:
        z=subprocess.run([K[0],'--emit-c-library',D+'/x',f],capture_output=True,text=True)
        if z.returncode: o='!! Cにならない'
        else:
            open(D+'/m.c','w').write(M); z=subprocess.run(['gcc-14','-w','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all','m.c','x.c','-o','m'],cwd=D,capture_output=True,text=True)
            o='!! 組めない' if z.returncode else o
            if not z.returncode: z=subprocess.run([D+'/m'],capture_output=True,text=True); o='!!! 壊れる' if z.returncode else o
    subprocess.run(['rm','-rf',D]); return s,t,o,len(q)>1 and q[1].returncode==0
if __name__=='__main__':
    s,n=int(sys.argv[1+1]),int(sys.argv[3]); K=[sys.argv[1]]+sys.argv[4:]; c=collections.Counter(); g=collections.Counter()
    with ProcessPoolExecutor(4) as x:
        for s,t,o,b in x.map(one,[(s+i,K) for i in range(n)],chunksize=8):
            c[o]+=1; c['基準も通す']+=b; c['失う']+=b and o[0]=='断'
            if o[0]=='!' : g[o]+=1; g[o]<3 and print(s,o,'\n'+t)
    for k,v in c.most_common(20): print(v,k)
