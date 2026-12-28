struct T { a: HeapArray<u8>, k: usize }
fn f(t: ref<read,T>, w: span<write,u8>, d: u32) -> u8 { let s = array_span(t@a); if (d > u32(0) && len(s) > usize(0) && len(w) > usize(0)) { let v = read(element(s, usize(0))); if (v < u8(5)) { store(element(w, usize(0)), u8(255)); let z = f(t, w, d - u32(1)); let q = read(element(s, usize(0))); u8(250) + v } else { u8(0) } } else { u8(0) } }
fn main() -> unit { unit }
