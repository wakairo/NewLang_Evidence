fn three() -> u8 { u8(3) }

fn main() -> unit {
    let v = three();
    assert(v == u8(4));
    unit
}
