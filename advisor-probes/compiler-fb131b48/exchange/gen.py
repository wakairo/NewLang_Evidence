import sys
def prog(kind,n):
    body={'grow':'''    let s = array_span(p@data);
    if (used >= len(s)) { if (!grow(p, usize(64))) { return false; } else { unit } } else { unit };
''','fixed':'''    let s = array_span(p@data);
    if (used >= len(s)) { if (!wipe(p, usize(64))) { return false; } else { unit } } else { unit };
'''}[kind]
    t='''struct Pile { data: HeapArray<u8>, used: usize }
fn grow(p: ref<write,Pile>, n: usize) -> bool {
    match try_heap_array<u8>(n) {
        None => { false },
        Some(big) => { release_heap(replace(p@data, big)); store(p@used, usize(0)); true },
    }
}
fn wipe(p: ref<write,Pile>, n: usize) -> bool {
    match try_heap_array<u8>(n) {
        None => { false },
        Some(big) => { release_heap(big); store(p@used, usize(0)); true },
    }
}
fn push(p: ref<write,Pile>, x: u8) -> bool {
    let used = read(p@used);
'''+body.replace('let s = array_span(p@data);\n    if (used >= len(s))','let room = { let s = array_span(p@data); len(s) };\n    if (used >= room)')+'''    let at = read(p@used);
    let s = array_span(p@data);
    if (at >= len(s)) { return false; } else { unit };
    store(element(s, at), x);
    store(p@used, at + usize(1));
    true
}
'''
    # levels of helpers: each calls the one below three times
    prev='push(p, x)'
    for k in range(1,n+1):
        t+=f'fn put{k}(p: ref<write,Pile>, x: u8) -> bool {{\n    let a = {prev};\n    let b = {prev};\n    let c = {prev};\n    a && b && c\n}}\n'; prev=f'put{k}(p, x)'
    t+='''fn main() -> unit {
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(first) => {
            let q = Pile { data: first, used: usize(0) };
            let ok = loan_write(q) { |w| put%d(w, u8(1)) };
            let Pile { data, used } = q;
            release_heap(data)
        },
    }
}
'''%n
    return t
for k in('grow','fixed'):
    for n in range(1,7): open(f'/tmp/p/{k}_{n}.nl','w').write(prog(k,n))
