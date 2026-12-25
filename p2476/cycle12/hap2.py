"""A heap array chosen on the same way as a link, so that the ways are kept apart."""
import sys
import table as M
from table import *
HA="HeapArray<u8>"
def tk(v,size,back=''):return f"let {v} = match try_heap_array<u8>(usize({size})) {{ None => {{ {back} assert(false); return unit; }}, Some(b) => {{ b }}, }};\n"
FN2=f"""fn some(n: usize) -> {OH} {{ try_heap_array<u8>(n) }}
fn both(on: bool, a: ptr<Node>, b: ptr<Node>, x: {HA}, y: {HA}, stable: ref<read,LifetimeDomain>) -> {HA} {{ if (on) {{ {LK}; release_heap(y); return x; }} else {{ release_heap(x); return y; }} }}
"""
LKI=lambda k:f"loan_read(life) {{ |stable| link(p0, Option<ptr<Node>>::Some(p{k}), stable) }}; loan_read(life) {{ |stable| link(p{k}, Option<ptr<Node>>::Some(p0), stable) }};"
ARR=lambda k,sx,sy,inner:(f"match some(usize({sx})) {{ None => {{ unit }}, Some(x) => {{ match some(usize({sy})) {{ None => {{ release_heap(x); unit }}, Some(y) => {{ {inner} unit }}, }} }}, }};\n")
CI=lambda k:f"let h = if (f{k}) {{ {LKI(k)} release_heap(y); x }} else {{ release_heap(x); y }};"
CF=lambda k:"let h = "+loan(f"both(f{k}, p0, p{k}, x, y, stable)")+";"
AT=lambda i:f"let v = loan_read(h) {{ |q| read(element(array_span(q), usize({i}))) }};"
CK=lambda i:f"let v = loan_read(h) {{ |q| let s = array_span(q); if (usize({i}) < len(s)) {{ read(element(s, usize({i}))) }} else {{ u8(0) }} }};"
def mk(c,sx,sy,use,rel="release_heap(h);"):return lambda k:ARR(k,sx,sy,c(k)+use+rel)+PART(k)+end(k)
for nm,c in(('if',CI),('関数',CF)):
    M.T.update({
    f'配列{nm}/選んで解放':('ok',1,mk(c,2,2,''),lambda n:nxt(0)),
    f'配列{nm}/長さを確かめて使い、解放':('ok',1,mk(c,2,4,CK(3)),lambda n:nxt(0)),
    f'配列{nm}/短い方の範囲で使い、解放':('ok',1,mk(c,2,4,AT(1)),lambda n:nxt(0)),
    f'配列{nm}/長い方の範囲で使う':('bad',1,mk(c,2,4,AT(3)),lambda n:nxt(0)),
    f'配列{nm}/長い方の範囲で使う（逆）':('bad',1,mk(c,4,2,AT(3)),lambda n:nxt(0)),
    f'配列{nm}/漏らす':('bad',1,mk(c,2,2,'',''),lambda n:nxt(0)),
    f'配列{nm}/二重に解放':('bad',1,mk(c,2,2,'',"release_heap(h); release_heap(h);"),lambda n:nxt(0)),
    })
M.FN+=FN2
if __name__=='__main__':
    for name in M.T:
        if name.startswith('配列') and (len(sys.argv)<3 or re.search(sys.argv[2],name)):
            print('##',name,M.T[name][0])
            for n in(1,2,4,8):print(n,' | '.join('%d %s %.0fms kept %d trials %d'%run(text(name,n),m)[:5] for m in(sys.argv[1] if len(sys.argv)>1 else '013')),flush=True)
