fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
fn total(s: span<read,u8>) -> usize {
    loop (i = usize(0), acc = usize(0)) {
        if (i < len(s)) {
            if (acc <= usize(1000000)) {
                let v = read(element(s, i));
                continue(i + usize(1), acc + usize(v));
            } else { return acc; }
        } else { return acc; }
    }
}
fn tail(s: Option<span<read,u8>>, skip: usize) -> Option<usize> {
    match s {
        None => { return Option<usize>::None; },
        Some(t) => {
            if (skip <= len(t)) {
                let rest = subspan(t, skip, len(t) - skip);
                return Option<usize>::Some(total(rest));
            } else { return Option<usize>::None; }
        },
    }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    let a = match tail(Option<span<read,u8>>::Some(s), usize(x)) {
        None => { usize(5000) },
        Some(t) => { t },
    };
    let b = match tail(Option<span<read,u8>>::None, usize(0)) {
        None => { usize(10000) },
        Some(t) => { t },
    };
    add_cap(a, b)
}
