"""「前と同じ1つの数」という事実が遅れて崩れる形。初めの値は全部 b の写し。くり返しの後や中で、b について確かめた事を c0 に使う。python3 lateid.py newlangc…"""
import sys,run,collections
from concurrent.futures import ThreadPoolExecutor
from late import IDX
L=[]; rd=lambda v,f='':f'loan_read({v}) {{ |r| read(r{f}) }}'
DEC='struct P { a: u8, n: usize }\nsum O { N, S(usize), }\n'
# 種類：(型, b から作る式, 悪い値 w から作る式, c0 を使って確かめと使用をする式)
T4=lambda o:IDX(o).replace(f'usize({o})',o)
KD={'数':('usize','b','w',lambda x:f'if (b < usize(4)) {{ let v = {rd(x)}; {T4("v")} }} else {{ u8(0) }}'),
'数 逆に確かめる':('usize','b','w',lambda x:f'let v = {rd(x)}; if (v < usize(4)) {{ {T4("b")} }} else {{ u8(0) }}'),
'数 引き算':('usize','b','w',lambda x:f'let v = {rd(x)}; if (usize(3) <= b) {{ let y = v - usize(3); u8(0) }} else {{ u8(0) }}'),
'数 等しいと言う':('usize','b','w',lambda x:f'let v = {rd(x)}; let y = if (v == b) {{ u8(1) }} else {{ u8(200) }}; {IDX("y")}'),
'数 長さとして':('usize','b','w',lambda x:f'match try_heap_array<u8>(b) {{ None => {{ u8(0) }}, Some(h) => {{ let v = {rd(x)}; let o = if (usize(0) < v) {{ loan_read(h) {{ |r| let s = array_span(r); read(element(s, v - usize(1))) }} }} else {{ u8(0) }}; release_heap(h); o }}, }}'),
'欄':('P','P { a: u8(1), n: b }','P { a: u8(1), n: w }',lambda x:f'if (b < usize(4)) {{ let v = {rd(x,"@n")}; {T4("v")} }} else {{ u8(0) }}'),
'欄 全部':('P','P { a: u8(1), n: b }','P { a: u8(1), n: w }',lambda x:f'if (b < usize(4)) {{ let P {{ a, n }} = {rd(x)}; {T4("n")} }} else {{ u8(0) }}'),
'中身':('O','O::S(b)','O::S(w)',lambda x:f'if (b < usize(4)) {{ match {rd(x)} {{ N => {{ u8(0) }}, S(v) => {{ {T4("v")} }}, }} }} else {{ u8(0) }}'),
'真偽':('bool','b < usize(4)','true',lambda x:f'let v = {rd(x)}; if (v) {{ {T4("b")} }} else {{ u8(0) }}'),
'真偽 否定':('bool','usize(4) <= b','false',lambda x:f'let v = {rd(x)}; if (v) {{ u8(0) }} else {{ {T4("b")} }}'),
'要素':('Array<usize,2>','Array<usize,2> { b, b }','Array<usize,2> { w, w }',lambda x:f'if (b < usize(4)) {{ let v = loan_read({x}) {{ |r| read(element(array_span(r), usize(1))) }}; {T4("v")} }} else {{ u8(0) }}')}
KD['数 差']=('usize','b','w',lambda x:f'let v = {rd(x)}; if (b <= usize(9)) {{ let y = usize(9) - v; u8(0) }} else {{ u8(0) }}')
for kd,(T,g,bad,use) in KD.items():
  for ok,same in((True,0),(True,1),(False,0)):
    for K in(0,1,2,3,5):
        for w,mv in (('store',lambda d,s,i:f'let g{i} = {rd(s)}; loan_write({d}) {{ |w| store(w, g{i}) }}; '),('replace',lambda d,s,i:f'let g{i} = {rd(s)}; let o{i} = loan_write({d}) {{ |w| replace(w, g{i}) }}; '),('関数',lambda d,s,i:f'let g{i} = {rd(s)}; loan_write({d}) {{ |w| put(w, g{i}) }}; ')):
            put=f'fn put(w: ref<write, {T}>, v: {T}) -> unit {{ store(w, v); }}\n'*(w=='関数')
            ini='let e = '+g+'; '+''.join(f'let c{i} = e; ' for i in range(max(K,1)))+f'let c{max(K,1)} = {("e" if same else g) if ok else bad}; '
            sh=''.join(mv(f'c{i}',f'c{i+1}',i) for i in range(max(K,1)))
            def add(n,body): L.append((f'{kd} K{K} {w} {n}{"（同じ値）"*same}','良' if ok else '悪',DEC+put+f'fn f(b: usize, w: usize, c: bool) -> u8 {{ {body} }}\nexport(c) fn go(c: bool, d: bool) -> u8 {{ let x0 = f(usize(3), usize(99), c); let x1 = f(usize(99), usize(1), c); f(usize(5), usize(1), c) }}\nfn main() -> unit {{ unit }}\n',kd))
            if K==0: add('if',ini+f'if (c) {{ {sh}}} else {{ unit }}; '+use('c0')); continue
            lp=lambda N,s:f'loop (i = u8(0)) {{ if (i >= u8({N})) {{ break unit; }} else {{ unit }}; {s}continue(i + u8(1)); }}; '
            add('後',ini+lp(K,sh)+use('c0')); add('中',ini+lp(K+1,f'let u = {{ {use("c0")} }}; '+sh)+'u8(0)')
            add('腕',ini+lp(K,f'if (c) {{ {sh}}} else {{ unit }}; ')+use('c0')); add('内側',ini+lp(K+1,f'let u = {{ {use("c0")} }}; '+f'loop (j = u8(0)) {{ if (j >= u8(1)) {{ break unit; }} else {{ unit }}; {sh}continue(j + u8(1)); }}; ')+'u8(0)')
            add('return',ini+f'loop (i = u8(0)) {{ if (i >= u8({K})) {{ return {{ {use("c0")} }}; }} else {{ unit }}; {sh}continue(i + u8(1)); }}')
        if K: 
            pv=', '.join(f'p{i} = e' for i in range(K))+f', p{K} = '+(g if ok else bad); nx=', '.join(f'p{i+1}' for i in range(K))+f', p{K}'
            L.append((f'{kd} K{K} 運ぶ 後','良' if ok else '悪',DEC+f'fn f(b: usize, w: usize, c: bool) -> u8 {{ let e = {g}; let x = loop ({pv}, i = u8(0)) {{ if (i >= u8({K})) {{ break p0; }} else {{ unit }}; continue({nx}, i + u8(1)); }}; {use("x")} }}\nexport(c) fn go(c: bool, d: bool) -> u8 {{ let x0 = f(usize(3), usize(99), c); let x1 = f(usize(99), usize(1), c); f(usize(5), usize(1), c) }}\nfn main() -> unit {{ unit }}\n',kd))
if __name__=='__main__':
    V='-v' in sys.argv
    for k in [a for a in sys.argv[1:] if a[0]!='-']:
        with ThreadPoolExecutor(4) as p: R=list(p.map(lambda g: run.run(k,g[2]),L))
        by=collections.defaultdict(collections.Counter); bad=collections.defaultdict(list); dg=collections.Counter(); print('##',k,len(L))
        for (n,ok,t,kd),(q,lb,g,r) in zip(L,R):
            by[kd][ok+('受理' if q==0 else '断る')]+=1
            if ok=='悪' and (q==0 or lb==0): bad['誤受理 '+r[:4]].append(n)
            elif r and r!='動いた': bad['!!! '+r[:100]].append(n)
            elif (q==0)!=(lb==0): bad['食い違い'].append(n)
            dg[ok+' '+g]+=q!=0
        for a,b in by.items(): print('   ',a,dict(b))
        for a,b in bad.items(): print('  ',a,len(b),b[:12])
        print(dg.most_common(8))
