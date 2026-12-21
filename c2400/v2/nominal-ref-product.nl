struct Cell { value: u8, marker: u8 }
fn capture(r: ref<read,Cell>) -> Cell { read(r) }
fn main() -> unit { unit }
