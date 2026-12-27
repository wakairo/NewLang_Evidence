// a place found in one input, used in another | plain position
fn go(one: span<read,u8>, other: span<read,u8>, at: usize) -> u8 { if (at < len(other)) { read(element(other, at)) } else { u8(0) } }
fn main() -> unit { unit }
