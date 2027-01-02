"""再帰の関数が、自分の引数（番号、span、ref、数）について当たり前とした事が、呼び先の分に数えられないか（#2596 段2、3つ目の原因、Tの L3.nl）。
要素を読む番号、読んだ値を次の番号にする、書く、長さの確かめ、短い関数を、自分への呼出しの前と後に置く。1人の輪と2人の輪。集合 own:種:本数。"""
import random
T='struct Nod { kind: u8, left: usize }\nstruct Ins { op: u8, slot: usize }\nstruct Bag { v: u8, n: usize }\n'
HF='''fn emit(code: span<write,Ins>, count: ref<write,usize>, v: Ins) -> bool { let at = read(count); if (at < len(code)) { store(element(code, at), v); store(count, at + usize(1)); true } else { false } }
fn none(code: span<write,Ins>, count: ref<write,usize>, v: Ins) -> bool { false }
fn sum2(nodes: span<read,Nod>, b: ref<read,Bag>, at: usize) -> u8 { if (at < len(nodes)) { let e = read(element(nodes, at)); e@kind } else { u8(1) } }
fn fill(b: ref<write,Bag>, c: ref<read,Bag>, v: u8) -> u8 { store(b@n, usize(2)); let t = read(c@n); if (t < usize(3)) { v } else { u8(1) } }
'''
P='nodes: span<read,Nod>, at: usize, code: span<write,Ins>, count: ref<write,usize>, b: ref<write,Bag>, r: ref<read,Bag>, depth: u8'
def body(r,me):
    n=0; t='if (depth == u8(0)) { return u8(1); } else { unit }; '; U=['u8(1)']; I=['at','usize(0)']; known=False
    if r.random()<.8: t+='if (at >= len(nodes)) { return u8(0); } else { unit }; '; known=True
    for _ in range(r.randint(2,7)):
        n+=1; z=r.random(); i=r.choice(I); u=r.choice(U)
        if z<.25: t+=f'let e{n} = read(element(nodes, {"at" if known and r.random()<.95 else i})); '; U.append(f'e{n}@kind'); I.append(f'e{n}@left')
        elif z<.55: t+=f'let g{n} = {me}(nodes, {i}, code, count, b, {"r" if r.random()<.93 else "b"}, depth - u8(1)); '; U.append(f'g{n}')
        elif z<.68: t+=f'let h{n} = {r.choice(("emit","none"))}(code, count, Ins {{ op: {u}, slot: {i} }}); '
        elif z<.80: t+=f'let s{n} = {r.choice(("sum2",)*30+("raw",))}(nodes, {r.choice(("r","b"))}, {r.choice(("at",i))}); '; U.append(f's{n}')
        elif z<.88: t+=f'let f{n} = fill(b, {"r" if r.random()<.9 else "b"}, {u}); '; U.append(f'f{n}')
        elif z<.94: t+=f'if (at < len(code)) {{ store(element(code, at), Ins {{ op: {u}, slot: {i} }}) }} else {{ unit }}; '
        else: t+=f'let k{n} = read(count); '; I.append(f'k{n}')
    return t+r.choice(U)+' '
def prog(seed):
    r=random.Random(seed); two=r.random()<.4; o=f'fn walk({P}) -> u8 {{ {body(r,"step" if two else "walk")}}}\n'
    if two: o+=f'fn step({P}) -> u8 {{ {body(r,r.choice(("walk","step")))}}}\n'
    z='Nod { kind: u8(1), left: usize(%d) }'; L=r.choice(((1,0),(1,1),(0,1)) if r.random()<.9 else ((1,7),))
    go=f'let ns = Array<Nod,2> {{ {z%L[0]}, {z%L[1]} }}; let cs = Array<Ins,2> {{ Ins {{ op: u8(0), slot: usize(0) }}, Ins {{ op: u8(0), slot: usize(0) }} }}; let ct = usize(0); let b1 = Bag {{ v: u8(1), n: usize(1) }}; let b2 = Bag {{ v: u8(1), n: usize(1) }}; '
    R='''fn raw(nodes: span<read,Nod>, b: ref<read,Bag>, at: usize) -> u8 { let e = read(element(nodes, at)); e@kind }
''' if 'raw(' in o else ''
    return T+HF+R+o+f'export(c) fn go(c: bool, d: bool) -> u8 {{ {go}loan_read(ns) {{ |x| loan_write(cs) {{ |y| loan_write(ct) {{ |z| loan_write(b1) {{ |p| loan_read(b2) {{ |q| walk(array_span(x), usize(0), array_span(y), z, p, q, u8(4)) }} }} }} }} }} }}\nfn main() -> unit {{ unit }}\n'
if __name__=='__main__':
    import sys; print(prog(int(sys.argv[1])))
