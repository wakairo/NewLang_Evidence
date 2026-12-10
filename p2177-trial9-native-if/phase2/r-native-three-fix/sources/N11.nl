struct Cell { field0: bool }
struct Report { picked: bool, current: Cell, snapshot: Cell }

fn r9witness(choose: bool) -> Report {
    let cell = Cell { field0: usize(2) < usize(9) };
    let saved = cell;
    if (choose) {
        let displaced0 = cell@field0;
        displaced0;
        Report { picked: displaced0, current: cell, snapshot: saved }
    } else {
        let displaced0 = cell@field0;
        displaced0;
        Report { picked: displaced0, current: cell, snapshot: saved }
    }
}

fn main() -> unit {
    let yes = usize(2) < usize(9);
    let no = usize(9) < usize(2);
    r9witness(yes);
    r9witness(no);
    r9witness(yes);
    unit
}
