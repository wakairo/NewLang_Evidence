# every index x every None/Some pattern x which array: the value read must be the slot's own
import itertools
o=[]
k=0
for pat in range(16):
    k+=1
    def s(i,b): return f'Option<u8>::Some(u8({b+i}))' if pat>>i&1 else 'Option<u8>::None'
    def t(i,b): return f'Option<u8>::Some(u8({b+i}))' if not pat>>i&1 else 'Option<u8>::None'
    b=[f'    let a = Array<Option<u8>,4>{{ {", ".join(s(i,10) for i in range(4))} }};',f'    let c = Array<Option<u8>,4>{{ {", ".join(t(i,20) for i in range(4))} }};']
    for n,f,base in(('a',s,10),('c',t,20)):
        for i in range(4):
            e=base+i if 'Some' in f(i,0) else 0
            b.append(f'    loan_read({n}) {{ |w|\n        let v = match read(element(array_span(w), usize({i}))) {{ None => {{ u8(0) }}, Some(x) => {{ x }}, }};\n        assert(v == u8({e}));\n        unit\n    }};')
    o.append(f'fn p{k}() -> unit {{\n'+'\n'.join(b)+'\n    unit\n}\n')
open('/tmp/t35/vals.nl','w').write('\n'.join(o)+'\nfn main() -> unit {\n'+''.join(f'    p{i}();\n' for i in range(1,17))+'    unit\n}\n')
