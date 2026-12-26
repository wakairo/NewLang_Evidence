# `}` で終わる式の後の演算子（#2543 の構文の直し）。各例は (名前, 本体, 仕様どおりの値)。python3 syntax.py コンパイラ…
# 値は、`{ … }` で式が終わり、後の演算子が全体に掛かる読み方で決めた。None は断られるべき例。
import sys,subprocess,tempfile,re
P='struct S { a:u8, b:u8 }\nfn id(x:u8)->u8 { x }\n'
F=lambda b,p='c:bool':f'fn f({p})->u8 {{ {b} }}\n'
R={}
for c in('true','false'):
    T=c=='true'
    for o,g in(('+',lambda a,b:a+b),('*',lambda a,b:a*b),('-',lambda a,b:a-b)):
        R[f'if{o}-{c}']=(F(f'let r = if (c) {{ u8(9) }} else {{ u8(5) }} {o} u8(3); r'),c,g(9 if T else 5,3))
        R[f'tail-if{o}-{c}']=(F(f'if (c) {{ u8(9) }} else {{ u8(5) }} {o} u8(3)'),c,g(9 if T else 5,3))
        R[f'right-if{o}-{c}']=(F(f'let r = u8(20) {o} if (c) {{ u8(9) }} else {{ u8(5) }}; r'),c,g(20,9 if T else 5))
        R[f'both{o}-{c}']=(F(f'let r = if (c) {{ u8(9) }} else {{ u8(5) }} {o} if (c) {{ u8(2) }} else {{ u8(4) }}; r'),c,g(*((9,2) if T else (5,4))))
        R[f'chain{o}-{c}']=(F(f'let r = if (c) {{ u8(30) }} else {{ u8(25) }} {o} u8(3) + u8(1); r'),c,(g(30 if T else 25,3)+1))
        R[f'elseif{o}-{c}']=(F(f'let r = if (c) {{ u8(9) }} else if (c) {{ u8(1) }} else {{ u8(6) }} {o} u8(2); r'),c,g(9 if T else 6,2))
        R[f'match{o}-{c}']=(F(f'let v = if (c) {{ Option<u8>::Some(u8(9)) }} else {{ Option<u8>::None }}; let r = match v {{ None => {{ u8(5) }}, Some(x) => {{ u8(8) }}, }} {o} u8(3); r'),c,g(8 if T else 5,3))
        R[f'loop{o}-{c}']=(F(f'let r = loop (i = usize(0)) {{ if (i < usize(2)) {{ continue(i + usize(1)); }} else {{ break u8(7); }} }} {o} u8(3); r'),c,g(7,3))
        R[f'loan{o}-{c}']=(F(f'let s = u8(6); let r = loan_read(s) {{ |p| read(p) }} {o} u8(3); r'),c,g(6,3))
    R[f'cmp-{c}']=(F('let r = if (c) { u8(9) } else { u8(5) } < u8(6); if (r) { u8(1) } else { u8(2) }'),c,2 if T else 1)
    R[f'arm-inner-{c}']=(F('if (c) { u8(9) + u8(1) } else { u8(5) + u8(2) }'),c,10 if T else 7)
    R[f'stmt-{c}']=(F('let mutv = u8(1); if (c) { unit } else { unit }; mutv + u8(3)'),c,4)
    R[f'post@-{c}']=(F('let r = if (c) { S{a:u8(1),b:u8(2)} } else { S{a:u8(3),b:u8(4)} }@a; r'),c,1 if T else 3)
    R[f'lit@-{c}']=(F('let r = S{a:u8(1),b:u8(2)}@b + u8(1); r'),c,3)
    R[f'cond-{c}']=(F('if (if (c) { u8(1) } else { u8(2) } == u8(1)) { u8(8) } else { u8(9) }'),c,8 if T else 9)
    R[f'arg-{c}']=(F('id(if (c) { u8(1) } else { u8(2) } + u8(5))'),c,6 if T else 7)
R['fnbody+']=('fn f(c:bool)->u8 { u8(1) } + u8(2)\n','true',None)
R['fnbody@']=('fn f(c:bool)->S { S{a:u8(1),b:u8(2)} }@a\n','true',None)
R['juxta']=(F('let r = if (c) { u8(1) } else { u8(2) } u8(3); r'),'true',None)
R['paren']=(F('let r = if (c) { u8(1) } else { u8(2) } (u8(3)); r'),'true',None)
def run(k,t):
    with tempfile.TemporaryDirectory() as d:
        open(d+'/i.nl','w').write(t); a=subprocess.run([k,'--check','i.nl'],cwd=d,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',a.stderr); loc=re.search(r':(\d+:\d+)',a.stderr)
        if a.returncode: return f'{a.returncode}:{m and m[1]}@{loc and loc[1]}'
        b=subprocess.run([k,'--emit-c17-to','o.c','i.nl'],cwd=d,capture_output=True,text=True)
        if b.returncode: return 'Cにならない '+b.stderr[:90]
        r=''
        for cc in('gcc-14','clang'):
            q=subprocess.run([cc,'-std=c17','-O1','-w','o.c','-o','o'],cwd=d,capture_output=True,text=True)
            if q.returncode: return cc+' '+q.stderr[:90]
            z=subprocess.run(['./o'],cwd=d,capture_output=True,text=True); r+='0' if not z.returncode else 'x'
        return '合う' if r=='00' else '値が違う'
if __name__=='__main__':
    import collections; ks=sys.argv[1:]; C=[collections.Counter() for _ in ks]
    for n,(f,a,v) in R.items():
        t=P+f+(f'fn main()->unit {{ let z = f({a}); assert(z == u8({v})); unit }}\n' if v is not None else 'fn main()->unit { unit }\n')
        r=[run(k,t) for k in ks]
        for c,x in zip(C,r): c[x if x=='合う' or '違う' in x else 'Cにならない' if 'Cに' in x else '断る（正しい）' if v is None and x[0].isdigit() else '受理（誤り）' if v is None else '断る']+=1
        if v is None or r[-1]!='合う': print(n,v,*r,sep=' | ')
    [print(k,dict(c)) for k,c in zip(ks,C)]
