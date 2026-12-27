fn between(x: u8, lo: u8, hi: u8) -> bool { x >= lo && x <= hi }
fn digit(x: u8) -> bool { between(x, u8(48), u8(57)) }
fn lower(x: u8) -> bool { between(x, u8(97), u8(122)) }
fn upper(x: u8) -> bool { between(x, u8(65), u8(90)) }
fn letter(x: u8) -> bool { lower(x) || upper(x) }
fn word(x: u8) -> bool { letter(x) || digit(x) || x == u8(95) }
fn count(s: span<read,u8>) -> usize {
    loop (i = usize(0), n = usize(0)) {
        if (i < len(s)) {
            if (word(read(element(s, i)))) {
                if (n < usize(1000)) { continue(i + usize(1), n + usize(1)); } else { return n; }
            } else { continue(i + usize(1), n); }
        } else { break n; }
    }
}
fn main() -> unit {
    let text = Array<u8,9>{u8(97), u8(95), u8(57), u8(32), u8(90), u8(64), u8(91), u8(48), u8(122)};
    let n = loan_read(text) { |r| count(array_span(r)) };
    assert(n == usize(6));
}
