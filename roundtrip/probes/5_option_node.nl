struct Node { mem: HeapArray<u8> }
fn clr_new() -> Option<Node> {
    match try_heap_array<u8>(usize(8)) { None => { Option<Node>::None }, Some(b) => { Option<Node>::Some(Node { mem: b }) }, }
}
fn main() -> unit { match clr_new() { None => { unit }, Some(n) => { let Node { mem } = n; release_heap(mem) }, } }
