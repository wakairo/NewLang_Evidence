fn a(s: span<write,u8>) -> unit { unit }
fn b(s: span<read,u8>) -> unit { a(s) }
fn main() -> unit { unit }
