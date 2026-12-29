struct Stage { number: usize, root: LifetimeDomain }
fn build(around: bool) -> Stage {
    let fresh = Stage { number: usize(100), root: lifetime_domain() };
    loop (here = fresh) {
        let Stage { number, root } = here;
        if (number == usize(100)) {
            continue(Stage { number: usize(219), root: root });
        } else {
            if (around) {
                break Stage { number: usize(39), root: root };
            } else {
                finalize_domain(root); break Stage { number: usize(83), root: lifetime_domain() };
            }
        }
    }
}
fn main() -> unit {
    let Stage { number: a, root: first } = build(true);
    let Stage { number: b, root: second } = build(false);
    assert(a == usize(39));
    assert(b == usize(83));
    finalize_domain(first);
    finalize_domain(second)
}
