sum Parsed { Empty, Value(u32), Bad(usize), }
struct Scan { ok: bool, at: usize, acc: u32 }
fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
fn work(s: span<read,u8>) -> Parsed {
    let end = loop (i = usize(0), acc = u32(0), ok = true) {
        if (ok) {
            if (i < len(s)) {
                let b = read(element(s, i));
                if (b < u8(48)) { continue(i, acc, false); } else {
                    if (b > u8(57)) { continue(i, acc, false); } else {
                        if (acc <= u32(6000)) {
                            let digit = b - u8(48);
                            let shifted = acc * u32(10);
                            continue(i + usize(1), shifted + u32(digit), true);
                        } else { continue(i, acc, false); }
                    }
                }
            } else { break Scan { ok: true, at: i, acc: acc }; }
        } else { break Scan { ok: false, at: i, acc: acc }; }
    };
    let Scan { ok, at, acc } = end;
    if (ok) {
        if (at == usize(0)) { Parsed::Empty } else { Parsed::Value(acc) }
    } else { Parsed::Bad(at) }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match work(s) {
        Empty => { usize(70000) },
        Value(v) => { usize(v) },
        Bad(i) => { add_cap(usize(80000), i) },
    }
}
