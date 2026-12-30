struct Pair { front: HeapArray<u8>, back: HeapArray<u8> }
fn flip(p: ref<write,Pair>) -> bool {
    match try_heap_array<u8>(usize(1)) {
        None => { false },
        Some(spare) => {
            let f = replace(p@front, spare);
            let b = replace(p@back, f);
            release_heap(replace(p@front, b));
            true
        },
    }
}
fn main() -> unit { match try_heap_array<u8>(usize(4)) { None => { unit }, Some(a) => {
  match try_heap_array<u8>(usize(6)) { None => { release_heap(a) }, Some(b) => {
    let p = Pair { front: a, back: b };
    let r = loop (i = u8(0)) { if (i < u8(3)) { let ok = loan_write(p) { |w| flip(w) }; continue(i + u8(1)); } else { break i; }; };
    let n = loan_read(p) { |q| len(array_span(q@front)) };
    let Pair { front, back } = p; release_heap(front); release_heap(back);
    assert(n == usize(6)) }, } }, } }
