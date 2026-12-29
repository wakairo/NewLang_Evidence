struct Cell { left: u8, right: u8 }
fn one_update() -> u8 {
    let cell = Cell { left: u8(17), right: u8(91) };
    let previous = loop () {
        break loan_write(cell@left) { |w| replace(w, u8(36)) };
    };
    let now = cell@left;
    let unaffected = cell@right;
    assert(now == u8(36));
    assert(unaffected == u8(91));
    previous
}
fn through() -> u8 { one_update() }
fn main() -> unit {
    let a = through();
    assert(a == u8(17));
}
