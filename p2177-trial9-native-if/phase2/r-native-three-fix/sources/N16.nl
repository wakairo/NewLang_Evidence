fn r9witness(choose: bool) -> Report {
    let cell = Cell { member15: u8(116), member14: usize(2) < usize(9), member13: usize(270), member12: u8(95), member11: usize(9) < usize(2), member10: usize(231), member9: u8(74), member8: usize(2) < usize(9), member7: usize(192), member6: u8(53), member5: usize(9) < usize(2), member4: usize(153), signal: u8(32), trail: usize(2) < usize(9), spare: usize(114), tally: usize(101) };
    let saved = cell;
    let held = Holder { item: if (choose) {
        let displaced0 = loan_write(cell@tally) { |edge0| replace(edge0, usize(32)) };
        displaced0;
        displaced0
    } else {
        let displaced0 = loan_write(cell@tally) { |edge0| replace(edge0, usize(47)) };
        displaced0;
        displaced0
    } };
    Report { picked: held@item, current: cell, snapshot: saved }
}

struct Cell { tally: usize, spare: usize, trail: bool, signal: u8, member4: usize, member5: bool, member6: u8, member7: usize, member8: bool, member9: u8, member10: usize, member11: bool, member12: u8, member13: usize, member14: bool, member15: u8 }
struct Holder { item: usize }
struct Report { picked: usize, current: Cell, snapshot: Cell }

fn main() -> unit {
    let yes = usize(2) < usize(9);
    let no = usize(9) < usize(2);
    r9witness(yes);
    r9witness(no);
    r9witness(yes);
    unit
}
