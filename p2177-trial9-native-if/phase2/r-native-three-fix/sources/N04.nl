struct Cell { field0: usize, field1: usize, field2: bool }
struct Report { picked: usize, current: Cell, snapshot: Cell }

fn r9witness(choose: bool) -> Report {
    let cell = Cell { field0: usize(101), field1: usize(114), field2: usize(2) < usize(9) };
    let saved = cell;
    let selected = if (choose) {
        let displaced0 = loan_write(cell@field0) { |edge0| replace(edge0, usize(32)) };
        displaced0;
        displaced0
    } else {
        let displaced0 = loan_write(cell@field0) { |edge0| replace(edge0, usize(47)) };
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
