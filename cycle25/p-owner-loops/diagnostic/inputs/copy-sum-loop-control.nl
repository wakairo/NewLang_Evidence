sum Marker { Value(u8), Empty, }
fn main() -> unit {
    let first = Marker::Value(u8(1));
    let seen = loop (current = first) { break current; };
    let value = match seen {
        Value(number) => { number },
        Empty => { u8(0) },
    };
    assert(value == u8(1))
}
