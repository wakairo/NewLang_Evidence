# joins.py と同じ問いを、入れ子の if、3つの腕の match、if の値を捨てる・後で返す、くり返しの中の match、かたまりの中で書く。答えの決め方も同じ
#   python3 joinctx.py [--run] newlangc…
import sys,collections,itertools
from concurrent.futures import ThreadPoolExecutor
import joins as j
L=lambda b,e:f'loop (i=usize(0)) {{ if (i < n) {{ {b} continue(i + usize(1)); }} else {{ {e} }} }}'
F={'nested':lambda a,b,x,y,R:f'if (c) {{ if (n < usize(1)) {{ {b} {y} }} else {{ {a} {x} }} }} else {{ {b} {y} }}',
'nested-ret':lambda a,b,x,y,R:f'if (c) {{ if (n < usize(1)) {{ {b} return {y}; }} else {{ {a} return {x}; }} }} else {{ {b} return {y}; }}',
'match':lambda a,b,x,y,R:f'let m=if (c) {{ Option<u8>::Some(u8(1)) }} else {{ Option<u8>::None }}; match m {{ None => {{ {b} {y} }}, Some(z) => {{ if (z == u8(1)) {{ {a} {x} }} else {{ {x} }} }}, }}',
'let':lambda a,b,x,y,R:f'let r=if (c) {{ {a} {x} }} else {{ {b} {y} }}; r',
'drop':lambda a,b,x,y,R:f'let r=if (c) {{ {a} {x} }} else {{ {b} {y} }}; {x}',
'block':lambda a,b,x,y,R:f'if (c) {{ {{ {a} unit }}; {x} }} else {{ {{ {b} unit }}; {y} }}',
'loop-match':lambda a,b,x,y,R:L(f'let m=if (c) {{ Option<u8>::Some(u8(1)) }} else {{ Option<u8>::None }}; match m {{ None => {{ unit }}, Some(z) => {{ {a} return {x}; }}, }};',f'{b} return {y};'),
'loop-each':lambda a,b,x,y,R:L(f'{a} if (c) {{ return {x}; }} else {{ unit }};',f'{b} return {y};'),
'loop-inner':lambda a,b,x,y,R:L(f'if (c) {{ {a} let g={L(f"if (c) {{ return {x}; }} else {{ unit }};","break unit;").replace("(i=","(e=").replace("i < n","e < n").replace("continue(i","continue(e")}; }} else {{ unit }};',f'{b} return {y};')}
j.FORM.update(F); S={}
for f,dst,(x,y),ret in itertools.product(F,[d for d in j.DST if d!='heap'],itertools.product('-50',repeat=2),j.RET):
    _,_,pre,call,rd,_=j.DST[dst]
    bad='0' in x+y and dst!='other-field'
    if f=='drop' and ret in('sum',) : pass
    cons=f'{pre} let r={call%"f(w,c,usize(2))"};'
    S[f'{f}/{dst}/{x}{y}/{ret}/{"bad" if bad else "ok"}']=j.D+j.body(f,dst,x,y,ret)+f'fn go(c: bool)->u8 {{ {cons} let k={rd}; let z=u8(10) / k; z }}\nfn main()->unit {{ let p=go(true); let q=go(false); unit }}\n'
for k in [a for a in sys.argv[1:] if a[0]!='-']:
    with ThreadPoolExecutor(4) as ex: R=list(ex.map(lambda t:j.run(k,t,'--run' in sys.argv),S.values()))
    c=collections.Counter(); w=collections.Counter()
    for n,r in zip(S,R):
        g=n.split('/')[-1]; ok=r[:2]=='OK'; c[g,ok]+=1
        if g=='ok' and not ok: w[n.split('/')[0],n.split('/')[1],r]+=1
        if ok and(g=='bad' or r[2:]): print('!!!',n,r)
    print(k,len(S),dict(c)); [print('  ',*x,y) for x,y in w.most_common(12)]
