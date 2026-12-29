struct Counted { number: usize, root: LifetimeDomain }
fn main() -> unit {
    let outside = u8(53);
    let start = Counted { number: usize(0), root: lifetime_domain() };
    let finished = loop (here = start) {
        let Counted { number, root } = here;
        if (number < usize(2)) {
            loan_write(outside) { |w| store(w, u8(88)) };
            continue(Counted { number: number + usize(1), root: root });
        } else {
            finalize_domain(root);
            break number;
        }
    };
    let after = loan_read(outside) { |r| read(r) };
    assert(finished == usize(2) && after == u8(88));
}
