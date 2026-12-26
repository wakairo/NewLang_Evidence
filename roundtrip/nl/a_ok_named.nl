// The C struct as it is. The addresses are numbers here, and Pank must not read
// them: C stores them as pointers, and C compilers may assume that a pointer
// and a uint64_t do not share memory.
struct Color { next: u64, prev: u64, fmt: u64, offt: i64, range: usize, val: i64, str: u64, invert: i32 }
struct Node { mem: HeapArray<u8> }
struct List { next: u64, prev: u64 }

// C functions. These bodies only give a type; the C ones replace them.
fn c_has_text(from: ref<read,Color>) -> bool { read(from@str) != u64(0) }
fn c_node_new() -> Option<HeapArray<u8>> { try_heap_array<u8>(usize(64)) }
fn c_text_dup(from: ref<read,Color>) -> Option<HeapArray<u8>> { try_heap_array<u8>(usize(1)) }
fn c_link(list: ref<write,List>, node: Node, from: ref<read,Color>, range: usize) -> unit { end_node(node) }
fn c_link_text(list: ref<write,List>, node: Node, from: ref<read,Color>, range: usize, text: HeapArray<u8>) -> unit {
    release_heap(text);
    end_node(node)
}

fn end_node(n: Node) -> unit { let Node { mem } = n; release_heap(mem) }

// 0: done, 1: no memory, 2: the offset does not fit. Unless 0, nothing changed.
fn split_color(u: ref<write,Color>, bcnt: u32, list: ref<write,List>) -> u8 {
    let offt = read(u@offt);
    let range = read(u@range);
    if (range <= usize(bcnt)) { return u8(2); } else { unit };
    if (offt > i64(9223372032559808512)) { return u8(2); } else { unit };
    let has_text = c_has_text(u);
    match c_node_new() {
        None => { return u8(1); },
        Some(mem) => {
            let node = Node { mem: mem };
            if (has_text) {
                match c_text_dup(u) {
                    None => { end_node(node); return u8(1); },
                    Some(text) => { c_link_text(list, node, u, usize(bcnt), text) },
                }
            } else { c_link(list, node, u, usize(bcnt)) }
        },
    };
    store(u@offt, offt + i64(bcnt));
    store(u@range, range - usize(bcnt));
    u8(0)
}
fn main() -> unit {
    let c = Color { next: u64(0), prev: u64(0), fmt: u64(0), offt: i64(0), range: usize(9), val: i64(0), str: u64(1), invert: i32(0) };
    let l = List { next: u64(0), prev: u64(0) };
    let r = loan_write(c) { |u| loan_write(l) { |w| split_color(u, u32(1), w) } };
    unit
}
