fn main() -> unit { unit }
export(c) fn go(p: bool) -> u8 { match try_heap_array<u8>(usize(1)) { None => { u8(0) }, Some(h1) => {
  match try_heap_array<u8>(usize(8)) { None => { release_heap(h1); u8(0) }, Some(h0) => {
    if (p) { let o = loan_write(h0) { |w| replace(w, h1) }; release_heap(o) } else { release_heap(h1) };
    let seen = loan_read(h0) { |h| let s = array_span(h); read(element(s, usize(3))) };
    release_heap(h0); seen }, } }, } }
