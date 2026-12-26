# exits.py の正しい例を、2つの出口の両方を通るように呼び、確保の失敗を1つずつ入れて ASan/LSan で動かす。 python3 exitsrun.py newlangc
import sys,collections
from concurrent.futures import ThreadPoolExecutor
import exits
sys.path.insert(0,'../f2535'); import owner
k=sys.argv[1]; c=collections.Counter()
C=lambda n,b,e:f'go(t, usize({n}), {b}, Option<usize>::{e}); '
M='fn main() -> unit { let a = match try_heap_array<u8>(usize(2)) { None => { return unit; }, Some(z) => { z }, }; loan_read(a) { |q| let t = array_span(q); '+''.join(C(n,b,e) for n in(0,3,5) for b,e in(('true','Some(usize(1))'),('false','None')))+'unit }; release_heap(a) }'
P=[(n,t.replace('fn main() -> unit { unit }',M)) for n,t in exits.S.items() if n.endswith('/ok') and not n.startswith('swap') and ('keep' in n)]
with ThreadPoolExecutor(4) as x:
    for (n,t),r in zip(P,x.map(lambda p: owner.run(k,p[1]) if exits.run(k,p[1])=='OK' else exits.run(k,p[1]),P)):
        c[r[:40]]+=1
        if r!='ran' and 'PRECISION' not in r: print('!!!',n,r[:300])
print(len(P),dict(c))
