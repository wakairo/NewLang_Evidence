"""deep.py DEPTH KIND APART: a tree of loops, one in another; each hands its owner on to the one inside, and the innermost replaces it.
KIND: ptr (replaced), kept (never replaced), heap (HeapArray, replaced), num (numbers alone)"""
import sys
HEAD='''struct T { y: ptr<u8>, a: Allocation, d: LifetimeDomain }
sum M { Got(T), No }
fn done(o: T) -> unit { let T { y, a, d } = o; let e = loan_exclusive_read(d) { |x| destroy(y, x) }; deallocate(a, erase_slot<u8>(e)); finalize_domain(d) }
fn make() -> M { match try_allocate_one<u8>() { None => { M::No }, Some(g) => { let OneBacking { allocation, raw } = g; let d = lifetime_domain(); let p = into_slot<u8>(raw); let y = loan_read(d) { |s| initialize(p, u8(1), s) }; M::Got(T { y: y, a: allocation, d: d }) }, } }
'''
def program(depth,kind,apart):
    ty={'ptr':'T','kept':'T','heap':'HeapArray<u8>','num':'usize'}[kind]
    def inner(v,i): 
        return {'ptr':f'match make() {{ Got(m) => {{ done({v}); continue(m, {i} + usize(1)); }}, No => {{ break {v}; }}, }}','kept':f'continue({v}, {i} + usize(1));','num':f'continue({v} % usize(7), {i} + usize(1));',
         'heap':f'match try_heap_array<u8>(usize(3)) {{ None => {{ break {v}; }}, Some(m) => {{ release_heap({v}); continue(m, {i} + usize(1)); }}, }}'}[kind]
    fns=[]
    def loop(k,start):
        v,i=f'o{k}',f'i{k}'
        if k==depth: body=inner(v,i)
        elif apart: fns.append(f'fn f{k+1}(a{k}: {ty}, n: usize) -> {ty} {{ {loop(k+1,f"a{k}")} }}\n'); body=f'let t{k} = f{k+1}({v}, n); continue(t{k}, {i} + usize(1));'
        else: body=f'let t{k} = {loop(k+1,v)}; continue(t{k}, {i} + usize(1));'
        return f'loop ({v} = {start}, {i} = usize(0)) {{ if ({i} < n) {{ {body} }} else {{ break {v}; }} }}'
    top=loop(1,'s')
    go=f'fn go(s: {ty}, n: usize) -> {ty} {{ {top} }}\n'
    main={'T':'match make() { Got(m) => { done(go(m, usize(2))) }, No => { unit }, }','HeapArray<u8>':'match try_heap_array<u8>(usize(2)) { None => { unit }, Some(m) => { release_heap(go(m, usize(2))) }, }','usize':'let z = go(usize(3), usize(2)); unit'}[ty]
    return HEAD+''.join(fns)+go+f'fn main() -> unit {{ {main} }}\n'
if __name__=='__main__': print(program(int(sys.argv[1]),sys.argv[2],len(sys.argv)>3))
