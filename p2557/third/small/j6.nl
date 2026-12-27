struct P { x: u8, y: u8 }
fn pick(k: usize) -> P {
    if (k == usize(0)) { P { x: u8(1), y: u8(2) } } else { if (k == usize(1)) { P { x: u8(3), y: u8(2) } } else { P { x: u8(4), y: u8(5) } } }
}
fn main() -> unit { unit }
