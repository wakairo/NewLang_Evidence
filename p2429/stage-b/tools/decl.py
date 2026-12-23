import subprocess
def prog(decl,ty,mk,mid,pre=''):
    return f'''{decl}
fn main() -> unit {{
{pre}match try_allocate_one<{ty}>() {{ None => {{ unit }}, Some(g0) => {{
let d = lifetime_domain();
let OneBacking {{ allocation, raw }} = g0; let a0 = allocation; let s0 = into_slot<{ty}>(raw);
let p0 = loan_read(d) {{ |s| initialize(s0, {mk}, s) }};
{mid}
let e0 = loan_exclusive_read(d) {{ |z| destroy(p0, z) }}; let r0 = erase_slot<{ty}>(e0); deallocate(a0, r0);
finalize_domain(d); unit }}, }}
}}
'''
N='Option<ptr<Node>>'
rd="let v = loan_read(d) { |s| let r = ref_from_ptr(read, p0, s); read(r%s) }; assert(v == %s);"
T={
'nested':prog(f'struct In {{ a: u8, b: usize }}\nstruct Node {{ nx: {N}, i: In, on: bool }}','Node',f'Node {{ nx: {N}::None, i: In {{ a: u8(3), b: usize(9) }}, on: true }}','let v = loan_read(d) { |s| let r = ref_from_ptr(read, p0, s); read(r@i) }; assert(v@b == usize(9));'),
'link-in-inner':prog(f'struct Links {{ nx: {N}, pv: {N} }}\nstruct Node {{ l: Links, v: u16 }}','Node',f'Node {{ l: Links {{ nx: {N}::None, pv: {N}::None }}, v: u16(7) }}',f"let w = loan_read(d) {{ |s| let w = ref_from_ptr(write, p0, s); replace(w@l, Links {{ nx: {N}::Some(p0), pv: {N}::None }}) }};\nlet l = loan_read(d) {{ |s| let r = ref_from_ptr(read, p0, s); read(r@l) }}; match l@nx {{ None => {{ assert(false); unit }}, Some(q) => {{ let v = loan_read(d) {{ |s| let r = ref_from_ptr(read, q, s); read(r@v) }}; assert(v == u16(7)); unit }}, }};"),
'mutual':prog('struct A { b: Option<ptr<B>>, v: u8 }\nstruct B { a: Option<ptr<A>>, w: u16 }','A','A { b: Option<ptr<B>>::None, v: u8(4) }',rd%('@v','u8(4)')),
'other':prog('struct Leaf { x: u16 }\nstruct Node { l: Option<ptr<Leaf>>, v: usize }','Node','Node { l: Option<ptr<Leaf>>::None, v: usize(4) }',rd%('@v','usize(4)')),
'array':prog(f'struct Node {{ nx: {N}, d: Array<u8, 4> }}','Node',f'Node {{ nx: {N}::None, d: Array<u8, 4>{{u8(1), u8(2), u8(3), u8(4)}} }}',''),
'larray':prog(f'struct Node {{ c: Array<{N}, 2>, v: u8 }}','Node',f'Node {{ c: Array<{N}, 2>{{{N}::None, {N}::None}}, v: u8(1) }}',''),
'optu8':prog(f'struct Node {{ nx: {N}, o: Option<u8> }}','Node',f'Node {{ nx: {N}::None, o: Option<u8>::None }}',''),
'i64':prog(f'struct Node {{ nx: {N}, o: i64, z: u32 }}','Node',f'Node {{ nx: {N}::None, o: i64(5), z: u32(8) }}',rd%('@o','i64(5)')),
'make':prog(f'struct Node {{ nx: {N}, o: bool, z: u16 }}\nfn make(z: u16) -> Node {{ Node {{ nx: {N}::None, o: true, z: z }} }}\nfn getz(r: ref<read, Node>) -> u16 {{ read(r@z) }}','Node','make(u16(8))',"let v = loan_read(d) { |s| let r = ref_from_ptr(read, p0, s); getz(r) }; assert(v == u16(8));"),
'three':prog(f'struct Node {{ z: u16, up: {N}, l: {N}, r: {N} }}','Node',f'Node {{ z: u16(3), up: {N}::None, l: {N}::None, r: {N}::None }}',rd%('@z','u16(3)')),
'five':prog(f'struct Node {{ a: {N}, b: {N}, c: {N}, e: {N}, f: {N} }}','Node',f'Node {{ a: {N}::None, b: {N}::None, c: {N}::None, e: {N}::None, f: {N}::None }}',''),
'link-array-link':prog(f'struct Node {{ nx: {N}, v: u8 }}','Node',f'Node {{ nx: {N}::None, v: u8(1) }}','let c = Array<ptr<Node>, 2>{p0, p0};'),
}
for k,s in T.items():
    open(k+'.nl','w').write(s)
    p=subprocess.run(['/tmp/w/n1',k+'.nl'],capture_output=True,text=True)
    if p.returncode: print(k,p.returncode,p.stderr.strip().splitlines()[:2]);continue
    open(k+'.c','w').write(p.stdout)
    c=subprocess.run(['/tmp/w/bin/gcc','-std=c17','-Wall','-Wextra','-Werror','-pedantic-errors','-O2','-fsanitize=address,undefined',k+'.c','-o',k+'.x'],capture_output=True,text=True)
    print(k,'CC '+c.stderr[:300] if c.returncode else subprocess.run(['./'+k+'.x'],capture_output=True).returncode)
