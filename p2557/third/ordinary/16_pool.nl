struct Node { key: u32, next: usize, live: bool }
struct List { nodes: HeapArray<Node>, first: usize, free: usize }
fn nil() -> usize { usize(4294967295) }
fn insert(l: ref<write,List>, key: u32) -> bool {
    let s = array_span(l@nodes);
    let at = read(l@free);
    if (at >= len(s)) { return false; } else { unit };
    let e = element(s, at);
    let after = read(e@next);
    store(e, Node { key: key, next: read(l@first), live: true });
    store(l@first, at);
    store(l@free, after);
    true
}
fn remove(l: ref<write,List>, key: u32) -> bool {
    let s = array_span(l@nodes);
    loop (prev = nil(), at = read(l@first), n = usize(0)) {
        if (at >= len(s) || n >= len(s)) { return false; } else { unit };
        let e = element(s, at);
        let next = read(e@next);
        if (read(e@key) != key) { continue(at, next, n + usize(1)); } else { unit };
        if (prev < len(s)) { let p = element(s, prev); store(p@next, next); } else { store(l@first, next); };
        store(e, Node { key: u32(0), next: read(l@free), live: false });
        store(l@free, at);
        return true;
    }
}
fn chain(l: ref<write,List>) -> unit {
    let s = array_span(l@nodes);
    loop (i = usize(0)) {
        if (i >= len(s)) { break unit; } else { unit };
        store(element(s, i), Node { key: u32(0), next: i + usize(1), live: false });
        continue(i + usize(1));
    };
    store(l@free, usize(0));
    store(l@first, nil());
}
fn main() -> unit {
    match try_heap_array<Node>(usize(3)) {
        None => { unit },
        Some(h) => {
            let l = List { nodes: h, first: nil(), free: usize(0) };
            let ok = loan_write(l) { |w|
                chain(w);
                insert(w, u32(5)) && insert(w, u32(6)) && insert(w, u32(7)) && remove(w, u32(6)) && insert(w, u32(8))
            };
            let List { nodes, first, free } = l;
            release_heap(nodes);
            assert(ok);
            assert(first == usize(1));
        },
    }
}
