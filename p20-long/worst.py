H='fn g(a: u32) -> u32 { a }\nfn main() -> unit { unit }\n'
def w(name,n,body,par='a: u32, b: bool'): open(f'/tmp/p20/ord/w{name}-{n}.nl','w').write(H+f'fn f({par}) -> u32 {{\n{body}\n}}\n')
for n in (100,200,500):
    w('flat',n,'\n'.join(f'let c{i} = if (b) {{ a }} else {{ u32({i}) }};' for i in range(n))+'\na')
    w('ret',n,'\n'.join(f'if (a == u32({i})) {{ return u32({i}); }} else {{ unit }};' for i in range(n))+'\na')
    w('chain',n,'let c0 = a;\n'+'\n'.join(f'let c{i+1} = if (c{i} > u32({i})) {{ c{i} - u32(1) }} else {{ c{i} }};' for i in range(n))+f'\nc{n}')
    w('loop',n,'loop (i = u32(0)) {\n'+'\n'.join(f'if (i == u32({i})) {{ continue(i + u32(1)); }} else {{ unit }};' for i in range(n))+'\nif (i < u32(1000)) { continue(i + u32(1)); } else { break i; }\n}')
for n in (10,20,40,60,100):
    w('nest',n,'\n'.join('if (a > u32(%d)) {'%i for i in range(n))+' a '+'\n'.join('} else { u32(%d) }'%i for i in range(n)))
    w('elseif',n,'\n'.join('if (a == u32(%d)) { u32(%d) } else {'%(i,i+1) for i in range(n))+' a '+'}'*n)
