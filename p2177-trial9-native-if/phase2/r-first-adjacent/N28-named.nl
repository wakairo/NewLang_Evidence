struct Cell { count: usize, marker: u8 }
struct Report { selected: usize, current: usize, neighbor: u8 }
fn relay(value: usize) -> usize { value }
fn r9witness(choose: bool) -> Report {
    let cell = Cell { count: usize(15), marker: u8(87) };
    let selected = relay(if (choose) {
        loan_write(cell@count) { |w|
            let numerator = usize(17);
            let calculated = numerator % usize(5);
            replace(w, usize(39));
            calculated
        }
    } else {
        loan_write(cell@count) { |w|
            let numerator = usize(20);
            let calculated = numerator % usize(6);
            replace(w, usize(58));
            calculated
        }
    });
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
