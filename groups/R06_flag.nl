struct Stop { hit: bool, at: usize }
struct Range { start: usize, count: usize }
sum Token { End, Sep, Word(Range), }
fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
fn work(s: span<read,u8>, x: u8) -> Token {
    let Stop { hit, at } = loop (i = usize(0)) {
        if (i < len(s)) {
            if (read(element(s, i)) == x) { break Stop { hit: true, at: i }; } else { continue(i + usize(1)); }
        } else { break Stop { hit: false, at: i }; }
    };
    if (at == usize(0)) {
        if (hit) { Token::Sep } else { Token::End }
    } else { Token::Word(Range { start: usize(0), count: at }) }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match work(s, x) {
        End => { usize(1) },
        Sep => { usize(2) },
        Word(r) => { add_cap(usize(100), r@count) },
    }
}
