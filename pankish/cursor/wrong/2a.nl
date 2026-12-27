// the input is released, its cursor used with the next input | A
// Cursor A: the struct holds the length and the place; the input goes beside it.
// size lets the functions notice an input of another length, and only that.
struct Cursor { size: usize, at: usize }
fn cursor(b: span<read,u8>) -> Cursor { Cursor { size: len(b), at: usize(0) } }
fn peek(b: span<read,u8>, c: ref<read,Cursor>) -> Option<u8> {
    let at = read(c@at);
    if (at < len(b)) { Option<u8>::Some(read(element(b, at))) } else { Option<u8>::None }
}
fn step(b: span<read,u8>, c: ref<write,Cursor>) -> unit { let at = read(c@at); if (at < len(b)) { store(c@at, at + usize(1)) } else { unit } }
fn make(h: ref<read,Array<u8,4>>) -> Cursor { cursor(array_span(h)) }
fn go(n: usize) -> bool {
  match try_heap_array<u8>(n) { None => { false }, Some(h) => {
    let c = loan_read(h) { |r| cursor(array_span(r)) };
    release_heap(h);
    match try_heap_array<u8>(n) { None => { false }, Some(k) => {
      let x = loan_read(k) { |r| loan_read(c) { |q| match peek(array_span(r), q) { None => { false }, Some(y) => { true }, } } };
      release_heap(k); x }, } }, } }
fn main() -> unit { unit }
