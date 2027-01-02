"""Domain を閉じる関数の、2〜4段の呼出し（#2596 段2）。下の関数は根を1つ終えて Domain を閉じる。上の関数は、ほかの根を先に終えてから渡す。
呼ぶ側は、残る根、別の Domain、確保の入れ違い、同じ根を混ぜる。   prog(種)。stage35.py の集合 fin:種:本数。"""
import random
from premnest35 import T,NO,SM,FIN
OWN='p: ptr<Node>, a: Allocation'; OW2=OWN+', q: ptr<Node>, b: Allocation'
def prog(seed):
    r=random.Random(seed); D=T+'fn peek(p: ptr<Node>, d: ref<read,LifetimeDomain>) -> u8 { let r = ref_from_ptr(read, p, d); read(r@seal) }\nfn poke(p: ptr<Node>, d: ref<read,LifetimeDomain>) -> u8 { let w = ref_from_ptr(write, p, d); store(w@seal, u8(7)); u8(1) }\nfn hop(p: ptr<Node>, d: ref<read,LifetimeDomain>) -> u8 { let r = ref_from_ptr(read, p, d); match read(r@next) { None => { u8(1) }, Some(z) => { peek(z, d) }, } }\n'
    look=lambda P,n,d='d':f'let v{n} = loan_read({d}) {{ |sx| {r.choice(("peek","poke","hop"))}({r.choice(P)}, sx) }}; ' if r.random()<.5 else ''
    one=[]; two=[]; rest=[]
    for i in range(r.randint(1,3)):   # 根1つ。s は見るだけか、渡すだけ
        b=look(['p','s'] if r.random()<.5 else ['p'],1)
        if one and r.random()<.6: b+=f'{r.choice(one)}(p, a, s, d)'
        else: b+=FIN('p','a','1','d')+(look(['s'],2) if r.random()<.3 else '')+'finalize_domain(d); u8(1)'
        D+=f'fn h{i}({OWN}, s: ptr<Node>, d: LifetimeDomain) -> u8 {{ {b} }}\n'; one.append(f'h{i}')
    for i in range(r.randint(0,2)):   # 根1つを終えて、Domain を返す
        D+=f'fn e{i}({OWN}, d: LifetimeDomain) -> Rest {{ '+look(['p'],1)+(f'{r.choice(rest)}(p, a, d)' if rest and r.random()<.6 else FIN('p','a','1','d')+'Rest { d: d, v: u8(1) }')+' }\n'; rest.append(f'e{i}')
    for i in range(r.randint(1,3)):   # 根2つ
        x,y=(('p','a'),('q','b'))[::r.choice((1,-1))]; b=look(['p','q','s'],1); c=r.random()
        if two and c<.4: b+=f'{r.choice(two)}({x[0]}, {x[1]}, {y[0]}, {y[1]}, s, d)'
        else:
            dd='d'
            if rest and r.random()<.5: b+=f'let z = {r.choice(rest)}({x[0]}, {x[1]}, d); let Rest {{ d: d9, v: u9 }} = z; '; dd='d9'
            else: b+=FIN(*x,'1','d')
            b+=look([y[0]],2,dd); S=r.choice(('s','s',x[0],y[0]))
            b+=f'{r.choice(one)}({y[0]}, {y[1]}, {S}, {dd})' if r.random()<.75 else FIN(*y,'2',dd)+f'finalize_domain({dd}); u8(1)'
        if r.random()<.25: b=f'if (c9 == u8(1)) {{ {b} }} else {{ '+FIN('p','a','7','d')+FIN('q','b','8','d')+'finalize_domain(d); u8(1) }'; b='let c9 = u8(1); '+b
        D+=f'fn k{i}({OW2}, s: ptr<Node>, d: LifetimeDomain) -> u8 {{ {b} }}\n'; two.append(f'k{i}')
    N=['x','y','z']; other=r.choice(['z']*3+['y']+[None]*3); dom=lambda n:'d2' if n==other else 'd1'; body='let d1 = lifetime_domain(); let d2 = lifetime_domain(); '; tail=''; have=[]
    for i,n in enumerate(N):
        clean=''.join(FIN(x+'r',x+'o',f'{x}{i}',dom(x)) for x in N[:i])+'finalize_domain(d1); finalize_domain(d2); '
        lk=lambda:SM(r.choice(have)) if have and r.random()<.4 else NO
        body+=f'match try_allocate_one<Node>() {{ None => {{ {clean}u8(0) }}, Some(g{n}) => {{ let OneBacking {{ allocation: {n}o, raw: {n}w }} = g{n}; let {n}p = into_slot<Node>({n}w); let {n}r = loan_read({dom(n)}) {{ |s| initialize({n}p, Node {{ seal: u8({i+1}), next: {lk()}, last: {NO} }}, s) }}; '; have.append(n+'r'); tail+='}, } '
    gone=other!='z' and r.random()<.7
    if gone: body+=FIN('zr','zo','g',dom('z'))
    A=[('xr','xo'),('yr','yo')][::r.choice((1,-1))]; s=r.choice(('zr','zr','xr','yr'))
    if r.random()<.12: A=[(A[0][0],A[1][1]),(A[1][0],A[0][1])]
    if r.random()<.25:
        body+=(FIN('yr','yo','y9',dom('y')) if r.random()<.8 else '')+f'let o = {one[-1]}(xr, xo, {s}, d1); '
    else: body+=f'let o = {two[-1]}({A[0][0]}, {A[0][1]}, {A[1][0]}, {A[1][1]}, {s}, d1); '
    body+=('' if gone or other!='z' else FIN('zr','zo','zl','d2'))+'finalize_domain(d2); '
    return D+f'export(c) fn go(c: bool) -> u8 {{ {body}o {tail}}}\nfn main() -> unit {{ unit }}\n'
if __name__=='__main__':
    import sys; print(prog(int(sys.argv[1])))
