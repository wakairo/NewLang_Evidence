struct Chunk { ch: u8, size: u16 }
sum Kind { Header(u16), Data(Chunk), Done, }
struct Reader { at: usize }
fn byte_at(s: span<read,u8>, r: ref<write,Reader>) -> Option<u8> {
    let i = read(r@at);
    if (i >= len(s)) { return Option<u8>::None; } else { unit };
    store(r@at, i + usize(1));
    Option<u8>::Some(read(element(s, i)))
}
fn two(s: span<read,u8>, r: ref<write,Reader>) -> Option<u16> {
    let hi = match byte_at(s, r) { None => { return Option<u16>::None; }, Some(b) => { b } };
    let lo = match byte_at(s, r) { None => { return Option<u16>::None; }, Some(b) => { b } };
    Option<u16>::Some({ u16(hi) * u16(256) } + u16(lo))
}
fn message(s: span<read,u8>, r: ref<write,Reader>) -> Option<Kind> {
    let tag = match byte_at(s, r) { None => { return Option<Kind>::None; }, Some(b) => { b } };
    if (tag == u8(1)) {
        match two(s, r) { None => { Option<Kind>::None }, Some(v) => { Option<Kind>::Some(Kind::Header(v)) } }
    } else {
        if (tag == u8(2)) {
            let ch = match byte_at(s, r) { None => { return Option<Kind>::None; }, Some(b) => { b } };
            match two(s, r) { None => { Option<Kind>::None }, Some(v) => { Option<Kind>::Some(Kind::Data(Chunk { ch: ch, size: v })) } }
        } else { Option<Kind>::Some(Kind::Done) }
    }
}
fn total(s: span<read,u8>) -> u32 {
    let r = Reader { at: usize(0) };
    loan_write(r) { |w| walk(s, w) }
}
fn walk(s: span<read,u8>, w: ref<write,Reader>) -> u32 {
    loop (sum = u32(0)) {
        if (sum > u32(1000000)) { return sum; } else { unit };
        match message(s, w) {
            None => { return sum; },
            Some(k) => {
                match k {
                    Header(v) => { continue(sum + u32(v)); },
                    Data(d) => { let c = u32(d@ch); continue({ sum + c } + u32(d@size)); },
                    Done => { return sum; },
                }
            },
        }
    }
}
fn main() -> unit {
    let t = Array<u8,8>{u8(1), u8(1), u8(0), u8(2), u8(5), u8(0), u8(9), u8(0)};
    let n = loan_read(t) { |r| total(array_span(r)) };
    assert(n == u32(270));
}
