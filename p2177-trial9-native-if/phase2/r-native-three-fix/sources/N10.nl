struct Payload { stamp: u8, amount: usize, ready: bool }
struct Cell { load: Payload, neighbor: u8 }
struct Report { old: Payload, current: Cell, snapshot: Cell }
fn r9witness(choose: bool) -> Report {
    let cell = Cell { load: Payload { stamp: u8(17), amount: usize(123), ready: usize(1) < usize(2) }, neighbor: u8(93) };
    let saved = cell;
    let old = if (choose) {
        loan_write(cell@load) { |left| replace(left, Payload { amount: usize(412), ready: usize(2) < usize(1), stamp: u8(29) }) }
    } else {
        loan_write(cell@load) { |right| replace(right, Payload { ready: usize(1) < usize(2), stamp: u8(61), amount: usize(735) }) }
    };
    Report { snapshot: saved, old: old, current: cell }
}
fn main() -> unit {
    let yes = usize(2) < usize(9);
    let no = usize(9) < usize(2);
    r9witness(yes);
    r9witness(no);
    r9witness(yes);
    unit
}
