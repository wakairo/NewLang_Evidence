struct Cell { field0: u8, field1: u8, field2: u8, field3: u8 }
struct Report { current: Cell, snapshot: Cell }

fn r9witness(choose: bool) -> Report {
    let cell = Cell { field0: u8(11), field1: u8(18), field2: u8(25), field3: u8(32) };
    let saved = cell;
    if (choose) {
        let displaced0 = loan_write(cell@field0) { |edge0| replace(edge0, u8(32)) };
        displaced0;
        displaced0
    } else {
        let displaced0 = loan_write(cell@field0) { |edge0| replace(edge0, u8(47)) };
        displaced0;
        displaced0
    };
    Report { current: cell, snapshot: saved }
}

fn main() -> unit {
    let yes = usize(2) < usize(9);
    let no = usize(9) < usize(2);
    r9witness(yes);
    r9witness(no);
    r9witness(yes);
    unit
}
