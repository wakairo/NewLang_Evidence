"""late.py の続き：2つの変数の大小。くり返しの前に lo <= hi を確かめ、数周後に崩れる。python3 latepair.py newlangc…"""
import sys,run
from concurrent.futures import ThreadPoolExecutor
L=[]
def add(n,ok,body,sig='a: usize, b: usize, x: usize, y: usize',call=('usize(1), usize(2), usize(5), usize(3)','usize(1), usize(2), usize(3), usize(5)')):
    L.append((n,'良' if ok else '悪',f'fn lo(w: ref<write, usize>, v: usize) -> unit {{ store(w, v); }}\n'*('lo(w' in body)+f'fn f({sig}, c: bool) -> usize {{ {body} }}\nexport(c) fn go(c: bool, d: bool) -> u8 {{ let r = f({call[1 if ok else 0]}, c); u8(1) }}\nfn main() -> unit {{ unit }}\n'))
for ok in(True,False):
    G='if (a <= b) { '+('if (x <= y) { ' if ok else ''); E=(' } else { usize(0) }' if ok else '')+' } else { usize(0) }'
    add('if',ok,G+'let p = a; let q = b; if (c) { loan_write(p) { |w| store(w, x) }; loan_write(q) { |w| store(w, y) }; } else { unit }; let u = loan_read(p) { |r| read(r) }; let v = loan_read(q) { |r| read(r) }; v - u'+E)
    for K in(1,2,3,5):
        pv=', '.join([f'p{i} = a, q{i} = b' for i in range(K)]+[f'p{K} = x, q{K} = y']); nx=', '.join([f'p{i+1}, q{i+1}' for i in range(K)]+[f'p{K}, q{K}'])
        add(f'運ぶ K{K} 中',ok,G+f'loop ({pv}, i = u8(0)) {{ if (i >= u8({K+1})) {{ break usize(0); }} else {{ unit }}; let u = q0 - p0; continue({nx}, i + u8(1)); }}'+E); add(f'運ぶ K{K} 後',ok,G+f'let z = loop ({pv}, i = u8(0)) {{ if (i >= u8({K})) {{ break q0 - p0; }} else {{ unit }}; continue({nx}, i + u8(1)); }}; z'+E)
        ini=''.join(f'let p{i} = a; let q{i} = b; ' for i in range(K))+f'let p{K} = x; let q{K} = y; '; rd=lambda v:f'loan_read({v}) {{ |r| read(r) }}'
        for w,fn in(('置く','store'),('関数で置く','lo')):
            sh=''.join(f'let g{i} = {rd(f"p{i+1}")}; let k{i} = {rd(f"q{i+1}")}; loan_write(p{i}) {{ |w| {fn}(w, g{i}) }}; loan_write(q{i}) {{ |w| {fn}(w, k{i}) }}; ' for i in range(K)); U=f'let u = {rd("p0")}; let v = {rd("q0")}; '
            add(f'{w} K{K} 中',ok,G+ini+f'loop (i = u8(0)) {{ if (i >= u8({K+1})) {{ break unit; }} else {{ unit }}; {U}let d = v - u; {sh}continue(i + u8(1)); }}; usize(0)'+E); add(f'{w} K{K} 後',ok,G+ini+f'loop (i = u8(0)) {{ if (i >= u8({K})) {{ break unit; }} else {{ unit }}; {sh}continue(i + u8(1)); }}; {U}v - u'+E)
if __name__=='__main__':
    for k in sys.argv[1:]:
        with ThreadPoolExecutor(4) as p: R=list(p.map(lambda g: run.run(k,g[2]),L))
        print('##',k,len(L),'良い受理',sum(g[1]=='良' and r[0]==0 for g,r in zip(L,R)),'悪い受理',[g[0] for g,r in zip(L,R) if g[1]=='悪' and (r[0]==0 or r[1]==0)],{r[2] for r in R}); print([(g[0],g[1],r[3][:200]) for g,r in zip(L,R) if r[3] not in('','動いた')][:3])
