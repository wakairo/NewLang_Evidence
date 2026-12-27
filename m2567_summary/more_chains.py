import sys
d,s=int(sys.argv[1]),sys.argv[2]
o=[]
T='let a = f{p}(%s); let b = f{p}(%s); let c = f{p}(%s);'
def three(n,t,args,base,extra=''):
    o.append(base)
    for i in range(1,d+1): o.append(f'fn f{i}{t} {{ '+(T.replace('{p}',str(i-1))%args)+' c }')
if s=='const': three(0,'(x: m32) -> m32',('x + m32(1)','a + m32(2)','b + m32(3)'),'fn f0(x: m32) -> m32 { x + m32(1) }'); o.append(f'fn main() -> i32 {{ let r = f{d}(m32(7)); i32(0) }}')
if s=='constu': three(0,'(x: u32) -> u32',('x','{ x / u32(2) }','{ x / u32(3) }'),'fn f0(x: u32) -> u32 { if (x < u32(1000)) { x + u32(1) } else { u32(0) } }'); o.append(f'fn main() -> i32 {{ let r = f{d}(u32(4000000000)); i32(0) }}')
if s=='shrink':
    o.append('fn f0(s: span<read,u8>) -> u8 { if (usize(0) < len(s)) { get(s, usize(0)) } else { u8(0) } }')
    for i in range(1,d+1): o.append(f'fn f{i}(s: span<read,u8>) -> u8 {{ if (usize(3) < len(s)) {{ let a = f{i-1}(subspan(s, usize(0), usize(1))); let b = f{i-1}(subspan(s, usize(1), usize(2))); let c = f{i-1}(s); c }} else {{ u8(0) }} }}')
    o.append(f'export(c) fn top(nonnull s: span<read,u8>) -> u8 {{ f{d}(s) }}')
if s=='two':
    o.append('fn f0(p: ref<write,u32>, q: ref<write,u32>) -> unit { store(p, read(q)); unit }')
    for i in range(1,d+1): o.append(f'fn f{i}(p: ref<write,u32>, q: ref<write,u32>) -> unit {{ f{i-1}(p, q); f{i-1}(q, p); f{i-1}(p, p); unit }}')
    o.append(f'export(c) fn top(nonnull p: ref<write,u32>, nonnull q: ref<write,u32>) -> unit {{ f{d}(p, q); unit }}')
if s=='own':
    o.append('fn f0(a: HeapArray<u8>) -> HeapArray<u8> { a }')
    for i in range(1,d+1): o.append(f'fn f{i}(a: HeapArray<u8>) -> HeapArray<u8> {{ let b = f{i-1}(a); let c = f{i-1}(b); let e = f{i-1}(c); e }}')
    o.append('fn main() -> i32 { match try_alloc_array_copy(usize(4), u8(0)) { None => { i32(1) }, Some(a) => { let b = f%d(a); free_array(b); i32(0) }, } }'%d)
print('\n'.join(o))
