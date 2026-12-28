struct Node { left: usize, key: u32 }
struct Pool { nodes: HeapArray<Node>, used: usize, spare: HeapArray<u16> }
fn build(p: ref<write,Pool>, k: span<read,u32>, at: usize, d: u32) -> usize {
    if (at >= len(k) || d == u32(0)) { return usize(0); } else { unit };
    let here = read(p@used);
    if (here >= len(array_span(p@nodes))) { return usize(0); } else { unit };
    let v = read(element(k, at));
    store(p@used, here + usize(1));
    let l = build(p, k, at + usize(1), d - u32(1));
    let now = read(p@used);
    let ns = array_span(p@nodes);
    if (here < len(ns)) { store(element(ns, here), Node { left: l, key: v }); } else { unit };
    let sp = array_span(p@spare);
    if (now < len(sp)) { store(element(sp, now), u16(5)); } else { unit };
    here
}
export(c) fn go(nonnull k: span<read,u32>, n: u32) -> u32 {
    let size = usize(n % u32(20));
    match try_heap_array<Node>(size) {
        None => { u32(0) },
        Some(ns) => { match try_heap_array<u16>(usize(n % u32(7))) {
            None => { release_heap(ns); u32(1) },
            Some(sp) => {
                let p = Pool { nodes: ns, used: usize(0), spare: sp };
                let r = loan_write(p) { |q| build(q, k, usize(0), u32(12)) };
                let out = loan_read(p) { |q| let s = array_span(q@nodes); if (r < len(s)) { let m = read(element(s, r)); m@key } else { u32(2) } };
                let Pool { nodes, used, spare } = p;
                release_heap(nodes); release_heap(spare);
                out
            },
        } },
    }
}
