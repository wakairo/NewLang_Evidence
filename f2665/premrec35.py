"""再帰の関数の中で、前提を持つ関数（ptr を読む、書く、たどる、終える）を呼ぶ乱数（#2596 段2、3つ目の原因）。premnest35.py の入口を再帰の関数に替え、
自分だけの輪と、2つの関数の輪を作る。再帰の関数は、ref と span の引数も受け、前提を持つ関数へ渡す。集合 rec:種:本数。"""
import random,re,premnest35
H='''struct Bag { a: u8, b: u8 }
fn put(x: ref<write,Bag>, y: ref<read,Bag>) -> u8 { store(x@a, u8(1)); read(y@a) }
fn look(x: ref<read,Bag>, s: span<read,u8>, i: usize) -> u8 { if (i < len(s)) { read(element(s, i)) } else { read(x@b) } }
fn mark(x: ref<write,Bag>, s: span<write,u8>) -> u8 { if (usize(0) < len(s)) { store(element(s, usize(0)), u8(2)) } else { unit }; store(x@b, u8(1)); u8(1) }
'''
P='k: u8, c: bool, x: ref<write,Bag>, y: ref<read,Bag>, s: span<write,u8>'
def prog(seed):
    r=random.Random(seed); t=premnest35.prog(seed); h,b=t.split('export(c) fn go(c: bool) -> u8 {'); b=b.split('}\nfn main')[0]; n=[0]
    two=r.random()<.4; me='mid' if two else 'rec'
    def call():
        n[0]+=1; i=n[0]; z=r.random(); a,d=('x','y') if r.random()<.85 else ('x','x')
        if z<.5: return f'let rr{i} = if (k < u8(2)) {{ {me}(k + u8(1), c, {a}, {d}, s) }} else {{ u8(1) }}; '
        if z<.68: return f'let pp{i} = put({a}, {d}); '
        if z<.84: return f'let ll{i} = look({r.choice("xy")}, s, usize(k)); '
        return f'let mm{i} = mark(x, s); '
    # 文の切れ目（同じ深さの「let 」の前）に、呼出しを入れる
    at=[m.start() for m in re.finditer(r'(?<=; )let ',b)]
    for q in sorted(r.sample(at,min(len(at),r.randint(1,4))),reverse=True): b=b[:q]+call()+b[q:]
    b=call()+b
    g=f'fn rec({P}) -> u8 {{ {b}}}\n'
    if two: g+=f'fn mid({P}) -> u8 {{ {call().replace("mid(","rec(")}if (k < u8(2)) {{ rec(k + u8(1), c, x, y, s) }} else {{ u8(1) }} }}\n'
    same=r.random()<.1
    go='let b1 = Bag { a: u8(1), b: u8(2) }; let b2 = Bag { a: u8(1), b: u8(2) }; let ar = Array<u8,4> { u8(1), u8(2), u8(3), u8(4) }; '
    return h+H+g+f'export(c) fn go(c: bool) -> u8 {{ {go}loan_write(b1) {{ |x| loan_read(b2) {{ |y| loan_write(ar) {{ |q| rec(u8(0), c, x, y, array_span(q)) }} }} }} }}\nfn main() -> unit {{ unit }}\n'
if __name__=='__main__':
    import sys; print(prog(int(sys.argv[1])))
