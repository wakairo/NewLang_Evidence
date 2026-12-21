struct Cell { value: u8, marker: u8 }
fn capture(r: ref<read,u8>) -> Cell { Cell { value: read(r), marker: u8(83) } }
fn main() -> unit { unit }
