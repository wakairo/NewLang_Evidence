struct Cell { count: usize, marker: u8 }
struct Report { selected: usize, current: usize, neighbor: u8 }
fn r9witness(choose: bool) -> Report {
    let cell = Cell { count: usize(15), marker: u8(87) };
    let selected = if (choose) {
        let calculated = usize(21) / usize(3);
        loan_write(cell@count) { |w| replace(w, usize(39)) };
        calculated
    } else {
        let calculated = usize(24) / usize(4);
        loan_write(cell@count) { |w| replace(w, usize(58)) };
        calculated
    };
    Report { selected: selected, current: cell@count, neighbor: cell@marker }
}
fn main() -> unit {
    let yes = usize(2) < usize(9);
    let no = usize(9) < usize(2);
    r9witness(yes);
    r9witness(no);
    r9witness(yes);
    unit
}
