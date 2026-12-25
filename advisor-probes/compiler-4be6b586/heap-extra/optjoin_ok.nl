fn f(s: span<read,u8>, k: usize) -> Option<u8> { if (k < len(s)) { Option<u8>::Some(read(element(s, k))) } else { Option<u8>::None } }
fn main() -> unit { let a = Array<u8,2>{u8(1), u8(2)}; let r = loan_read(a) { |x| f(array_span(x), usize(1)) }; match r { None => { unit }, Some(v) => { assert(v == u8(2)) }, }; unit }
