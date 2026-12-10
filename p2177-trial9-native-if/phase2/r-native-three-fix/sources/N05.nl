struct Cell { field0: bool, field1: usize, field2: bool, field3: u8 }
struct Report { picked: bool, current: Cell, snapshot: Cell }

fn r9witness(choose: bool) -> Report {
    let cell = Cell { field0: usize(2) < usize(9), field1: usize(114), field2: usize(2) < usize(9), field3: u8(32) };
    let saved = cell;
    let selected = if (choose) {
        let displaced0 = loan_write(cell@field0) { |edge0| replace(edge0, usize(2) < usize(9)) };
        displaced0;
        displaced0
    } else {
        let displaced0 = loan_write(cell@field0) { |edge0| replace(edge0, usize(9) < usize(2)) };
        displaced0;
        displaced0
    };
    Report { picked: selected, current: cell, snapshot: saved }
}

fn main() -> unit {
    let yes = usize(2) < usize(9);
    let no = usize(9) < usize(2);
    r9witness(yes);
    r9witness(no);
    r9witness(yes);
    unit
}
