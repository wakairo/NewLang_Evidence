struct Ring { buf: HeapArray<u8>, head: usize, count: usize }
fn push(q: ref<write,Ring>, x: u8) -> bool { let s = array_span(q@buf); let cap = len(s); let n = read(q@count); let h = read(q@head); if (n >= cap) { return false; } else { unit }; if (h >= cap) { return false; } else { unit }; let room = cap - h; let at = if (n < room) { h + n } else { n - room }; if (at < cap) { store(element(s, at), x) } else { unit }; store(q@count, n + usize(1)); true }
fn pop(q: ref<write,Ring>) -> Option<u8> { let s = array_span(q@buf); let n = read(q@count); let h = read(q@head); if (n == usize(0)) { return Option<u8>::None; } else { unit }; if (h >= len(s)) { return Option<u8>::None; } else { unit }; let v = read(element(s, h)); let k = h + usize(1); store(q@head, if (k == len(s)) { usize(0) } else { k }); store(q@count, n - usize(1)); Option<u8>::Some(v) }
fn main() -> unit {
let b = match try_heap_array<u8>(usize(3)) { None => { return unit; }, Some(g) => { g }, };
let q = Ring { buf: b, head: usize(0), count: usize(0) };
let x = loan_write(q) { |w| push(w, u8(5)) }; let y = loan_write(q) { |w| push(w, u8(6)) };
let z = loan_write(q) { |w| pop(w) }; let v = match z { None => { u8(0) }, Some(k) => { k }, }; assert(v == u8(5));
let Ring { buf, head, count } = q; release_heap(buf);
 unit }
