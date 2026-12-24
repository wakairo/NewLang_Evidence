sum Mode { Read, Write }
fn pick(m: Mode) -> u8 { match m { Read => { u8(1) }, Write => { u8(2) } } }
fn main() -> unit { let x = pick(Mode::Write); assert(x == u8(2)); unit }
