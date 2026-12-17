struct Pair { current: u8, sibling: u8 }
fn main() -> unit {
    let x = usize(4);
    let pair = Pair { current: u8(5), sibling: u8(12) };
    let value = loan_read(x) { |r| read(r) };
    let old = loan_write(pair@current) { |w| replace(w, u8(7)) };
    let current = pair@current;
    let sibling = pair@sibling;
    assert(value == usize(4));
    assert(old == u8(5));
    assert(current == u8(7));
    assert(sibling == u8(12));
    unit
}
