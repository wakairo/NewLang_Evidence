// Cursor A: the struct holds the length and the place; the input goes beside it.
// size lets the functions notice an input of another length, and only that.
struct Cursor { size: usize, at: usize }
fn cursor(b: span<read,u8>) -> Cursor { Cursor { size: len(b), at: usize(0) } }
fn peek(b: span<read,u8>, c: ref<read,Cursor>) -> Option<u8> {
    let at = read(c@at);
    if (at < len(b)) { Option<u8>::Some(read(element(b, at))) } else { Option<u8>::None }
}
fn step(b: span<read,u8>, c: ref<write,Cursor>) -> unit { let at = read(c@at); if (at < len(b)) { store(c@at, at + usize(1)) } else { unit } }
fn blanks(b: span<read,u8>, c: ref<write,Cursor>) -> unit {
    loop (n = u8(0)) { match peek(b, c) { None => { return unit; }, Some(x) => { if (x == u8(32)) { step(b, c); continue(n); } else { return unit; } }, } }
}
// The number at the cursor. None: no digit there, or too large.
fn number(b: span<read,u8>, c: ref<write,Cursor>) -> Option<u32> {
    loop (v = u32(0), any = false) {
        let x = match peek(b, c) { None => { u8(0) }, Some(y) => { y }, };
        if (x < u8(48) || x > u8(57)) { return if (any) { Option<u32>::Some(v) } else { Option<u32>::None }; } else { unit };
        if (v > u32(1000000)) { return Option<u32>::None; } else { unit };
        step(b, c);
        continue({ v * u32(10) } + u32(x - u8(48)), true);
    }
}
fn sum(b: span<read,u8>, c: ref<write,Cursor>) -> i64 {
    loop (total = i64(0)) {
        blanks(b, c);
        match number(b, c) { None => { return i64(-1); }, Some(v) => {
            if (total > i64(1000000000000)) { return i64(-1); } else { unit };
            let more = total + i64(v);
            blanks(b, c);
            match peek(b, c) { None => { return more; }, Some(x) => { if (x == u8(44)) { step(b, c); continue(more); } else { return i64(-1); } }, }
        }, }
    }
}
export(c) fn sum_a(nonnull b: span<read,u8>) -> i64 { let c = cursor(b); loan_write(c) { |w| sum(b, w) } }
