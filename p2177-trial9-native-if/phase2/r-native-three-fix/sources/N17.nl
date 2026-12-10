fn r9witness(choose: bool) -> Report {
    let cell = Cell { signal: u8(32), trail: usize(2) < usize(9), spare: usize(114), tally: usize(101) };
    let saved = cell;
    if (choose) {
        let displaced0 = loan_write(cell@tally) { |edge0| replace(edge0, usize(32)) };
        let displaced1 = loan_write(cell@tally) { |edge1| replace(edge1, usize(64)) };
        displaced0;
        displaced1;
        Report { picked: Choice { first: displaced0, last: displaced1 }, current: cell, snapshot: saved }
    } else {
        let displaced0 = loan_write(cell@tally) { |edge0| replace(edge0, usize(47)) };
        let displaced1 = loan_write(cell@tally) { |edge1| replace(edge1, usize(75)) };
        displaced0;
        displaced1;
        Report { picked: Choice { first: displaced0, last: displaced1 }, current: cell, snapshot: saved }
    }
}

struct Cell { tally: usize, spare: usize, trail: bool, signal: u8 }
struct Choice { first: usize, last: usize }
struct Report { picked: Choice, current: Cell, snapshot: Cell }

fn main() -> unit {
    let yes = usize(2) < usize(9);
    let no = usize(9) < usize(2);
    r9witness(yes);
    r9witness(no);
    r9witness(yes);
    unit
}
