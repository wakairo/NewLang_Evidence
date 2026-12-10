struct Cell { field0: usize, field1: usize, field2: bool, field3: u8 }
struct Choice { first: usize, last: usize }
struct Report { picked: Choice, current: Cell, snapshot: Cell }

fn r9witness(choose: bool) -> Report {
    let cell = Cell { field0: usize(101), field1: usize(114), field2: usize(2) < usize(9), field3: u8(32) };
    let saved = cell;
    let Choice { first, last } = if (choose) {
        let displaced0 = loan_write(cell@field0) { |edge0| replace(edge0, usize(32)) };
        let displaced1 = loan_write(cell@field0) { |edge1| replace(edge1, usize(64)) };
        displaced0;
        displaced1;
        Choice { first: displaced0, last: displaced1 }
    } else {
        let displaced0 = loan_write(cell@field0) { |edge0| replace(edge0, usize(47)) };
        let displaced1 = loan_write(cell@field0) { |edge1| replace(edge1, usize(75)) };
        displaced0;
        displaced1;
        Choice { first: displaced0, last: displaced1 }
    };
    Report { picked: Choice { first: first, last: last }, current: cell, snapshot: saved }
}

fn main() -> unit {
    let yes = usize(2) < usize(9);
    let no = usize(9) < usize(2);
    r9witness(yes);
    r9witness(no);
    r9witness(yes);
    unit
}
