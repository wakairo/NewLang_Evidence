// the input is released, then the cursor used | C
// Cursor C: the struct owns the input, so head, range and place are one value.
struct Cursor { data: HeapArray<u8>, at: usize }
fn cursor(data: HeapArray<u8>) -> Cursor { Cursor { data: data, at: usize(0) } }
fn close(c: Cursor) -> unit { let Cursor { data, at } = c; release_heap(data) }
fn peek(c: ref<read,Cursor>) -> Option<u8> {
    let s = array_span(c@data); let at = read(c@at);
    if (at < len(s)) { Option<u8>::Some(read(element(s, at))) } else { Option<u8>::None }
}
fn step(c: ref<write,Cursor>) -> unit { let s = array_span(c@data); let at = read(c@at); if (at < len(s)) { store(c@at, at + usize(1)) } else { unit } }
fn go(h: HeapArray<u8>) -> bool { let c = cursor(h); release_heap(h); let x = loan_read(c) { |r| match peek(r) { None => { false }, Some(y) => { true }, } }; close(c); x }
fn main() -> unit { unit }
