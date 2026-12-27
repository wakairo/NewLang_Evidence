sum Token { Number(i64), Plus, Minus, Times, Over, Open, Close, End, Bad, }
struct Lexed { next: usize, value: i64, kind: u8 }
fn is_digit(c: u8) -> bool { c >= u8(48) && c <= u8(57) }
fn number(s: span<read,u8>, from: usize) -> Lexed {
    loop (i = from, v = i64(0)) {
        if (i >= len(s) || v > i64(100000000)) { return Lexed { next: i, value: v, kind: u8(0) }; } else { unit };
        let c = read(element(s, i));
        if (is_digit(c)) {
            if (c < u8(48)) { return Lexed { next: i, value: v, kind: u8(0) }; } else { unit };
            continue(i + usize(1), { v * i64(10) } + i64(c - u8(48)));
        } else { return Lexed { next: i, value: v, kind: u8(0) }; }
    }
}
fn apply(a: i64, op: u8, b: i64) -> Option<i64> {
    let big = i64(1000000000);
    let low = i64(-1000000000);
    if (a > big || a < low || b > big || b < low) { return Option<i64>::None; } else { unit };
    if (op == u8(43)) { return Option<i64>::Some(a + b); } else { unit };
    if (op == u8(45)) { return Option<i64>::Some(a - b); } else { unit };
    if (op == u8(42)) { return Option<i64>::Some(a * b); } else { unit };
    if (op == u8(47)) {
        if (b == i64(0)) { return Option<i64>::None; } else { return Option<i64>::Some(a / b); }
    } else { unit };
    Option<i64>::None
}
fn eval(s: span<read,u8>) -> Option<i64> {
    let first = number(s, usize(0));
    loop (at = first@next, acc = first@value) {
        if (at >= len(s)) { return Option<i64>::Some(acc); } else { unit };
        let op = read(element(s, at));
        let rhs = number(s, at + usize(1));
        match apply(acc, op, rhs@value) {
            None => { return Option<i64>::None; },
            Some(v) => { continue(rhs@next, v); },
        }
    }
}
fn main() -> unit {
    let text = Array<u8,6>{u8(49), u8(50), u8(43), u8(51), u8(42), u8(50)};
    let got = loan_read(text) { |r| eval(array_span(r)) };
    match got { None => { assert(false); }, Some(v) => { assert(v == i64(30)); } }
}
