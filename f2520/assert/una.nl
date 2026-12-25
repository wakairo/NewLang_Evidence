fn unchecked(a: u8) -> u8 { a } fn assert(a: bool) -> unit { unit } fn f(s: span<read,u8>, a: usize) -> u8 { let n = len(s); assert(a < n); read(element(s, a)) } fn main() -> unit { unit }
