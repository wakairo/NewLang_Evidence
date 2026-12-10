struct Cell { field0: u8, field1: u8, field2: bool, field3: u8, field4: usize }
struct Choice { first: u8, last: u8 }
struct Report { picked: Choice, current: Cell, snapshot: Cell }

fn r9witness(choose: bool) -> Report {
    let cell = Cell { field0: u8(11), field1: u8(18), field2: usize(2) < usize(9), field3: u8(32), field4: usize(153) };
    let saved = cell;
    let selected = if (choose) {
        let displaced0 = loan_write(cell@field0) { |edge0| replace(edge0, u8(32)) };
        let displaced1 = loan_write(cell@field1) { |edge1| replace(edge1, u8(79)) };
        displaced0;
        displaced1;
        Choice { first: displaced0, last: displaced1 }
    } else {
        let displaced0 = loan_write(cell@field0) { |edge0| replace(edge0, u8(47)) };
        let displaced1 = loan_write(cell@field1) { |edge1| replace(edge1, u8(86)) };
        displaced0;
        displaced1;
        Choice { first: displaced0, last: displaced1 }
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
