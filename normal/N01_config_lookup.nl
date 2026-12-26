struct Range { start: usize, count: usize }
sum Lookup { Found(Range), Missing, Malformed(usize), }
struct Line { stop: usize, eq: usize, has_eq: bool }
fn scan_line(s: span<read,u8>, from: usize) -> Line {
    loop (i = from, eq = from, has_eq = false) {
        if (i < len(s)) {
            let c = read(element(s, i));
            if (c == u8(10)) { return Line { stop: i, eq: eq, has_eq: has_eq }; } else {
                if (c == u8(61)) {
                    if (has_eq) { continue(i + usize(1), eq, true); } else { continue(i + usize(1), i, true); }
                } else { continue(i + usize(1), eq, has_eq); }
            }
        } else { return Line { stop: i, eq: eq, has_eq: has_eq }; }
    }
}
fn lookup(s: span<read,u8>, key: u8) -> Lookup {
    loop (at = usize(0)) {
        if (at < len(s)) {
            let Line { stop, eq, has_eq } = scan_line(s, at);
            if (has_eq) {
                if (read(element(s, at)) == key && eq > at && eq < stop) {
                    let start = eq + usize(1);
                    if (start <= stop) { return Lookup::Found(Range { start: start, count: stop - start }); } else { return Lookup::Malformed(at); }
                } else {
                    if (stop < len(s)) { continue(stop + usize(1)); } else { return Lookup::Missing; }
                }
            } else { return Lookup::Malformed(at); }
        } else { return Lookup::Missing; }
    }
}
fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match lookup(s, x) {
        Missing => { usize(90000) },
        Malformed(at) => { add_cap(usize(80000), at) },
        Found(r) => { add_cap(if (r@start <= usize(1000)) { r@start * usize(100) } else { usize(0) }, r@count) },
    }
}
