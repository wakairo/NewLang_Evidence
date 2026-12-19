struct Sample { count: u8 }
sum Reading { Ready(Sample), Empty }
fn make_reading(value: u8) -> Reading {
    if (value == u8(0)) { Reading::Empty } else { Reading::Ready(Sample { count: value }) }
}
fn receive(bytes: Array<u8,2>) -> u8 {
    loan_read(bytes) { |root|
        let item = read(element(array_span(root), usize(1)));
        match make_reading(item) {
            Ready(sample) => { sample@count },
            Empty => { u8(41) },
        }
    }
}
fn main() -> unit {
    let filled = receive(Array<u8,2>{u8(99),u8(173)});
    let empty = receive(Array<u8,2>{u8(99),u8(0)});
    assert(filled == u8(173));
    assert(empty == u8(41));
    unit
}
