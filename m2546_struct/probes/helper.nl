struct Tok { kind: u32, start: i32, end: i32, size: i32 }
fn h(e: ref<write,Tok>) -> i32 { store(e@start, i32(7)); read(e@start) }
fn g(s: span<write,Tok>, i: usize) -> i32 { if (i < len(s)) { h(element(s, i)) } else { i32(0) } }
fn main() -> unit { let a = Array<Tok,2>{Tok { kind: u32(1), start: i32(2), end: i32(3), size: i32(0) }, Tok { kind: u32(1), start: i32(2), end: i32(3), size: i32(0) }}; let r = loan_write(a) { |w| g(array_span(w), usize(1)) }; assert(r == i32(7)) }
