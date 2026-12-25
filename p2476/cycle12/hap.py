"""A heap array handed back along one of two ways: which choices end, and are wrong programs refused?"""
import sys
from table import run
HA="HeapArray<u8>"
PRE=f"""fn chance() -> bool {{ match try_allocate_one<u8>() {{ None => {{ false }}, Some(b) => {{ let OneBacking {{ allocation, raw }} = b; deallocate(allocation, raw); true }}, }} }}
fn pick(c: bool, a: {HA}, b: {HA}) -> {HA} {{ if (c) {{ release_heap(b); return a; }} else {{ release_heap(a); return b; }} }}
fn both(c: bool, a: {HA}, b: {HA}) -> usize {{ let p = pick(c, a, b); let n = loan_read(p) {{ |q| len(array_span(q)) }}; release_heap(p); n }}
"""
def take(v,size,back=''):return f"let {v} = match try_heap_array<u8>(usize({size})) {{ None => {{ {back} return unit; }}, Some(b) => {{ b }}, }};\n"
def prog(n,step,after=lambda n:'',sx=2,sy=2,held=False):
    b=''
    for k in range(1,n+1):
        old=''.join(f"release_heap(p{j});" for j in range(1,k)) if held else ''
        b+=take(f'x{k}',sx,old)+take(f'y{k}',sy,f"release_heap(x{k});"+old)+f"let f{k} = chance();\n"+step(k)
    return PRE+"fn main() -> unit {\n"+b+after(n)+"unit\n}\n"
P=lambda k:f"let p{k} = pick(f{k}, x{k}, y{k});\n"
REL=lambda k:f"release_heap(p{k});\n"
IF=lambda k:f"let p{k} = if (f{k}) {{ release_heap(y{k}); x{k} }} else {{ release_heap(x{k}); y{k} }};\n"
AT=lambda k,i:f"let v{k} = loan_read(p{k}) {{ |q| read(element(array_span(q), usize({i}))) }};\n"
S={
'選んで解放（関数）':('ok',lambda n:prog(n,lambda k:P(k)+REL(k))),
'選んで解放（if）':('ok',lambda n:prog(n,lambda k:IF(k)+REL(k))),
'長さを使ってから解放':('ok',lambda n:prog(n,lambda k:P(k)+AT(k,1)+REL(k))),
'長さが違う2本、短い方の範囲で使う':('ok',lambda n:prog(n,lambda k:P(k)+AT(k,1)+REL(k),sx=2,sy=4)),
'関数の中で選んで解放し、長さを返す':('ok',lambda n:prog(n,lambda k:f"let m{k} = both(f{k}, x{k}, y{k});\n",sx=2,sy=4)),
'選んだ配列を最後まで持つ':('ok',lambda n:prog(n,P,lambda n:''.join(REL(k) for k in range(1,n+1)),held=True)),
'長さが違う2本、長い方の範囲で使う':('bad',lambda n:prog(n,lambda k:P(k)+AT(k,3)+REL(k),sx=2,sy=4)),
'同じ（逆）':('bad',lambda n:prog(n,lambda k:P(k)+AT(k,3)+REL(k),sx=4,sy=2)),
'最初の回の配列を、最後に長い方の範囲で使う':('bad',lambda n:prog(n,P,lambda n:AT(1,3)+''.join(REL(k) for k in range(1,n+1)),sx=2,sy=4,held=True)),
'同じ（逆の順）':('bad',lambda n:prog(n,P,lambda n:AT(1,3)+''.join(REL(k) for k in range(1,n+1)),sx=4,sy=2,held=True)),
'選ばなかった方を片方の経路で漏らす':('bad',lambda n:prog(n,lambda k:IF(k).replace(f'release_heap(y{k}); ','')+REL(k))),
'同じ（逆の経路）':('bad',lambda n:prog(n,lambda k:IF(k).replace(f'release_heap(x{k}); ','')+REL(k))),
'二重に解放':('bad',lambda n:prog(n,lambda k:P(k)+REL(k)+(REL(k) if k==1 else ''))),
'最後の回を解放しない':('bad',lambda n:prog(n,lambda k:P(k)+(REL(k) if k<n else ''))),
}
if __name__=='__main__':
    for name,(want,g) in S.items():
        print('##',name,want)
        for n in(1,2,4,8):print(n,' | '.join('%d %s %.0fms kept %d trials %d'%run(g(n),m)[:5] for m in(sys.argv[1] if len(sys.argv)>1 else '013')),flush=True)
