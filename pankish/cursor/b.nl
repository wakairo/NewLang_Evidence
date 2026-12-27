// Cursor B: a struct of C (cursor.h). Only the two functions can touch it.
extern(c, struct cursor) type Cursor;
unchecked extern(c, cursor_peek) fn c_peek(c: ref<read,Cursor>) -> i32;
unchecked extern(c, cursor_step) fn c_step(c: ref<write,Cursor>) -> unit;
fn low(x: i32) -> u8 { if (x >= i32(0) && x <= i32(255)) { u8(x) } else { u8(0) } }
// low is a function only because the compiler now stops at C with u8(x) inside Some.
fn peek(c: ref<read,Cursor>) -> Option<u8> { let x = c_peek(c); if (x >= i32(0)) { Option<u8>::Some(low(x)) } else { Option<u8>::None } }
fn step(c: ref<write,Cursor>) -> unit { c_step(c) }
fn blanks(c: ref<write,Cursor>) -> unit {
    loop (n = u8(0)) { match peek(c) { None => { return unit; }, Some(x) => { if (x == u8(32)) { step(c); continue(n); } else { return unit; } }, } }
}
// The number at the cursor. None: no digit there, or too large.
fn number(c: ref<write,Cursor>) -> Option<u32> {
    loop (v = u32(0), any = false) {
        let x = match peek(c) { None => { u8(0) }, Some(y) => { y }, };
        if (x < u8(48) || x > u8(57)) { return if (any) { Option<u32>::Some(v) } else { Option<u32>::None }; } else { unit };
        if (v > u32(1000000)) { return Option<u32>::None; } else { unit };
        step(c);
        continue({ v * u32(10) } + u32(x - u8(48)), true);
    }
}
fn sum(c: ref<write,Cursor>) -> i64 {
    loop (total = i64(0)) {
        blanks(c);
        match number(c) { None => { return i64(-1); }, Some(v) => {
            if (total > i64(1000000000000)) { return i64(-1); } else { unit };
            let more = total + i64(v);
            blanks(c);
            match peek(c) { None => { return more; }, Some(x) => { if (x == u8(44)) { step(c); continue(more); } else { return i64(-1); } }, }
        }, }
    }
}
export(c) fn sum_b_pk(nonnull c: ref<write,Cursor>) -> i64 { sum(c) }
