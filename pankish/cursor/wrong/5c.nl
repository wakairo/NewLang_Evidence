// a user writes the place directly | C
// Cursor C: the struct owns the input, so head, range and place are one value.
struct Cursor { data: HeapArray<u8>, at: usize }
fn cursor(data: HeapArray<u8>) -> Cursor { Cursor { data: data, at: usize(0) } }
fn close(c: Cursor) -> unit { let Cursor { data, at } = c; release_heap(data) }
fn peek(c: ref<read,Cursor>) -> Option<u8> {
    let s = array_span(c@data); let at = read(c@at);
    if (at < len(s)) { Option<u8>::Some(read(element(s, at))) } else { Option<u8>::None }
}
fn step(c: ref<write,Cursor>) -> unit { let s = array_span(c@data); let at = read(c@at); if (at < len(s)) { store(c@at, at + usize(1)) } else { unit } }
fn go(c: ref<write,Cursor>) -> unit { store(c@at, usize(999)) }
fn main() -> unit { unit }
