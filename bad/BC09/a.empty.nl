unchecked extern(c) fn x_clear(s: span<write,u8>) -> unit;
fn bad(s: span<read,u8>) -> unit { x_clear(s) }
fn main() -> unit { unit }
