struct Cursor { at: usize, sum: usize }
fn step(w: ref<write,Cursor>, s: span<read,u8>, x: u8) -> bool {
    let at = read(w@at);
    let sum = read(w@sum);
    if (at < len(s)) {
        let v = read(element(s, at));
        if (v == x) { false } else {
            if (sum <= usize(1000000)) {
                store(w@sum, sum + usize(v));
                store(w@at, at + usize(1));
                true
            } else { false }
        }
    } else { false }
}
fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
fn work(s: span<read,u8>, x: u8) -> Option<Cursor> {
    let c = Cursor { at: usize(0), sum: usize(0) };
    let hit = loop () {
        let more = loan_write(c) { |w| step(w, s, x) };
        if (more) { continue(); } else {
            let now = c@at;
            break now < len(s);
        }
    };
    if (hit) { Option<Cursor>::Some(c) } else { Option<Cursor>::None }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match work(s, x) {
        None => { usize(5000) },
        Some(c) => { add_cap(c@at, c@sum) },
    }
}
