struct Stack { buf: HeapArray<u32>, n: usize }
fn push(q: ref<write,Stack>, x: u32) -> bool { let s = array_span(q@buf); let n = read(q@n); if (n < len(s)) { store(element(s, n), x); store(q@n, n + usize(1)); true } else { false } }
fn pop(q: ref<write,Stack>) -> Option<u32> { let s = array_span(q@buf); let n = read(q@n); if (n == usize(0)) { return Option<u32>::None; } else { unit }; let k = n - usize(1); if (k >= len(s)) { return Option<u32>::None; } else { unit }; store(q@n, k); Option<u32>::Some(read(element(s, k))) }
fn main() -> unit {
let b = match try_heap_array<u32>(usize(3)) { None => { return unit; }, Some(g) => { g }, };
let q = Stack { buf: b, n: usize(0) };
let x = loan_write(q) { |w| push(w, u32(5)) }; let y = loan_write(q) { |w| push(w, u32(6)) };
let z = loan_write(q) { |w| pop(w) }; let v = match z { None => { u32(0) }, Some(k) => { k }, }; assert(v == u32(6));
let Stack { buf, n } = q; release_heap(buf);
 unit }
