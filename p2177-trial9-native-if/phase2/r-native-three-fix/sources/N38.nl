fn action(cell: Cell, choose: bool) -> Report {
    let saved = cell;
    let Choice { first, last } = if (choose) {
        let displaced0 = loan_write(cell@tally) { |edge0| replace(edge0, u8(32)) };
        let displaced1 = loan_write(cell@spare) { |edge1| replace(edge1, u8(79)) };
        displaced0;
        displaced1;
        Choice { first: displaced0, last: displaced1 }
    } else {
        let displaced0 = loan_write(cell@tally) { |edge0| replace(edge0, u8(47)) };
        let displaced1 = loan_write(cell@spare) { |edge1| replace(edge1, u8(86)) };
        displaced0;
        displaced1;
        Choice { first: displaced0, last: displaced1 }
    };
    Report { picked: Choice { first: first, last: last }, current: cell, snapshot: saved }
}
fn r9witness(choose: bool) -> Outer {
    let original = Cell { signal: u8(32), trail: u8(25), spare: u8(18), tally: u8(11) };
    let outcome = action(original, choose);
    Outer { original: original, report: outcome }
}

struct Cell { tally: u8, spare: u8, trail: u8, signal: u8 }
struct Choice { first: u8, last: u8 }
struct Report { picked: Choice, current: Cell, snapshot: Cell }
struct Outer { report: Report, original: Cell }

fn main() -> unit {
    let yes = usize(2) < usize(9);
    let no = usize(9) < usize(2);
    r9witness(yes);
    r9witness(no);
    r9witness(yes);
    unit
}
