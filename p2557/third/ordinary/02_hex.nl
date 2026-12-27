fn digit(v: u8) -> u8 {
    if (v < u8(10)) { v + u8(48) } else { if (v < u8(16)) { v + u8(87) } else { u8(63) } }
}
fn encode(from: span<read,u8>, to: span<write,u8>) -> Option<usize> {
    if (len(from) > { len(to) / usize(2) }) { return Option<usize>::None; } else { unit };
    loop (i = usize(0)) {
        if (i >= len(from)) { return Option<usize>::Some(i * usize(2)); } else { unit };
        let c = read(element(from, i));
        let at = i * usize(2);
        store(element(to, at), digit(c / u8(16)));
        store(element(to, at + usize(1)), digit(c % u8(16)));
        continue(i + usize(1));
    }
}
fn value(c: u8) -> Option<u8> {
    if (c >= u8(48) && c <= u8(57)) { return Option<u8>::Some(c - u8(48)); } else { unit };
    if (c >= u8(97) && c <= u8(102)) { return Option<u8>::Some(c - u8(87)); } else { unit };
    if (c >= u8(65) && c <= u8(70)) { return Option<u8>::Some(c - u8(55)); } else { unit };
    Option<u8>::None
}
sum Decoded { Done(usize), BadLength, BadDigit(usize), Full, }
fn decode(from: span<read,u8>, to: span<write,u8>) -> Decoded {
    let n = len(from);
    if ({ n % usize(2) } != usize(0)) { return Decoded::BadLength; } else { unit };
    let half = n / usize(2);
    if (half > len(to)) { return Decoded::Full; } else { unit };
    loop (i = usize(0)) {
        if (i >= half) { return Decoded::Done(half); } else { unit };
        let at = i * usize(2);
        let hi = match value(read(element(from, at))) { None => { return Decoded::BadDigit(at); }, Some(v) => { v } };
        let lo = match value(read(element(from, at + usize(1)))) { None => { return Decoded::BadDigit(at + usize(1)); }, Some(v) => { v } };
        store(element(to, i), { hi * u8(16) } + lo);
        continue(i + usize(1));
    }
}
fn main() -> unit {
    let src = Array<u8,3>{u8(0), u8(171), u8(255)};
    let hex = Array<u8,6>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let back = Array<u8,3>{u8(0), u8(0), u8(0)};
    let n = loan_read(src) { |s| loan_write(hex) { |h| encode(array_span(s), array_span(h)) } };
    let ok = match n { None => { false }, Some(k) => { k == usize(6) } };
    assert(ok);
    let d = loan_read(hex) { |h| loan_write(back) { |b| decode(array_span(h), array_span(b)) } };
    let good = match d { Done(k) => { k == usize(3) }, BadLength => { false }, BadDigit(at) => { false }, Full => { false } };
    assert(good);
    let last = loan_read(back) { |b| read(element(array_span(b), usize(1))) };
    assert(last == u8(171));
}
