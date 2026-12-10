fn r9witness(choose: bool, inner: bool) -> Report {
    let cell = Cell { live: u8(12), spare: u8(94) };
    let saved = cell;
    let selected = if (choose) {
        loan_write(cell@live) { |w| replace(w, u8(24)) };
        u8(23)
    } else {
        if (inner) {
            loan_write(cell@live) { |w| replace(w, u8(68)) };
            return Report { answer: cell@live, exit_tag: u8(1), current: cell@live, neighbor: cell@spare, saved: saved@live };
        } else {
            loan_write(cell@live) { |w| replace(w, u8(38)) };
            u8(37)
        }
    };
    loan_write(cell@live) { |w| replace(w, u8(77)) };
    Report { answer: selected, exit_tag: u8(2), current: cell@live, neighbor: cell@spare, saved: saved@live }
}
struct Cell { live: u8, spare: u8 }
struct Report { answer: u8, exit_tag: u8, current: u8, neighbor: u8, saved: u8 }
fn main() -> unit {
    let yes = usize(1) < usize(2);
    let no = usize(2) < usize(1);
    r9witness(yes, yes);
    r9witness(yes, no);
    r9witness(no, yes);
    r9witness(no, no);
    unit
}
