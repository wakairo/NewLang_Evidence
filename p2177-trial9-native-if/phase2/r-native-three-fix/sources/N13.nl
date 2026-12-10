struct Cell { field0: u8, field1: u8 }
struct Report { current: Cell, snapshot: Cell }

fn r9witness(choose: bool) -> Report {
    let cell = Cell { field0: u8(11), field1: u8(18) };
    let saved = cell;
    let finished = if (choose) {
        let displaced0 = loan_write(cell@field0) { |edge0| replace(edge0, u8(32)) };
        displaced0;
        unit
    } else {
        let displaced0 = cell@field0;
        displaced0;
        unit
    };
    finished;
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
