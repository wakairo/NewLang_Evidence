unchecked extern(c) fn h() -> u8;
unchecked extern(c) fn hb() -> bool;
struct B { data: HeapArray<u8>, n: u8 }
fn f(b: ref<write,B>, d: HeapArray<u8>) -> HeapArray<u8> { replace(b@data, d) }
export(c) fn go(a: u8, c: bool) -> u8 { match try_heap_array<u8>(usize(2)) { None => { u8(0) }, Some(d0) => { match try_heap_array<u8>(usize(8)) { None => { release_heap(d0); u8(0) }, Some(d1) => { let b = B { data: d0, n: u8(0) }; let o = loan_write(b) { |w| f(w, d1) }; release_heap(o); let v = loan_read(b) { |r| let q = array_span(r@data); if (usize(7) < len(q)) { read(element(q, usize(8))) } else { u8(0) } }; let B { data, n } = b; release_heap(data); v }, } }, } }
