// A view that C fills in. The text has an owner in its type; empty means NULL.
struct Color { text: HeapArray<u8>, offt: i64, range: usize, val: i64, fmt: u64, invert: i32 }
struct List { next: u64, prev: u64 }

// C functions. These bodies only give a type; the C ones replace them.
fn c_node_new() -> Option<HeapArray<u8>> { try_heap_array<u8>(usize(64)) }
fn c_text_dup(from: span<read,u8>) -> Option<HeapArray<u8>> { try_heap_array<u8>(usize(0)) }
fn c_link(list: ref<write,List>, node: HeapArray<u8>, unit_: Color) -> unit {
    let Color { text, offt, range, val, fmt, invert } = unit_;
    release_heap(text);
    release_heap(node)
}

// 0: done, 1: no memory, 2: the offset does not fit. Unless 0, nothing changed.
fn split_color(u: ref<write,Color>, bcnt: u32, list: ref<write,List>) -> u8 {
    let offt = read(u@offt);
    let range = read(u@range);
    if (range <= usize(bcnt)) { return u8(2); } else { unit };
    if (offt > i64(9223372032559808512)) { return u8(2); } else { unit };
    match c_node_new() {
        None => { return u8(1); },
        Some(node) => {
            match c_text_dup(array_span(u@text)) {
                None => { release_heap(node); release_heap(node); return u8(1); },
                Some(text) => {
                    c_link(list, node, Color { text: text, offt: offt, range: usize(bcnt), val: read(u@val), fmt: read(u@fmt), invert: read(u@invert) })
                },
            }
        },
    };
    store(u@offt, offt + i64(bcnt));
    store(u@range, range - usize(bcnt));
    u8(0)
}
fn main() -> unit {
    match try_heap_array<u8>(usize(1)) {
        None => { unit },
        Some(t) => {
            let c = Color { text: t, offt: i64(0), range: usize(9), val: i64(0), fmt: u64(0), invert: i32(0) };
            let l = List { next: u64(0), prev: u64(0) };
            let r = loan_write(c) { |u| loan_write(l) { |w| split_color(u, u32(1), w) } };
            let Color { text, offt, range, val, fmt, invert } = c;
            release_heap(text)
        },
    }
}
