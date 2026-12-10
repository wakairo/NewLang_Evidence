struct Cell { field0: usize, field1: usize, field2: bool, field3: u8 }
struct Choice { first: usize, last: usize }
struct Holder { item: Choice }
struct Report { picked: Choice, current: Cell, snapshot: Cell, other: Cell, other_snapshot: Cell }

fn r9witness(choose: bool) -> Report {
    let cell = Cell { field0: usize(101), field1: usize(114), field2: usize(2) < usize(9), field3: u8(32) };
    let saved = cell;
    let secondary = Cell { field0: usize(103), field1: usize(116), field2: usize(9) < usize(2), field3: u8(34) };
    let saved_secondary = secondary;
    let held = Holder { item: if (choose) {
        let displaced0 = loan_write(cell@field0) { |edge0| replace(edge0, usize(32)) };
        let displaced1 = loan_write(secondary@field0) { |edge1| replace(edge1, usize(79)) };
        displaced0;
        displaced1;
        Choice { first: displaced0, last: displaced1 }
    } else {
        let displaced0 = loan_write(cell@field0) { |edge0| replace(edge0, usize(47)) };
        let displaced1 = loan_write(secondary@field0) { |edge1| replace(edge1, usize(86)) };
        displaced0;
        displaced1;
        Choice { first: displaced0, last: displaced1 }
    } };
    Report { picked: held@item, current: cell, snapshot: saved, other: secondary, other_snapshot: saved_secondary }
}

fn main() -> unit {
    let yes = usize(2) < usize(9);
    let no = usize(9) < usize(2);
    r9witness(yes);
    r9witness(no);
    r9witness(yes);
    unit
}
