// Cursor C: the struct owns the input, so head, range and place are one value.
struct Cursor { data: HeapArray<u8>, at: usize }
fn cursor(data: HeapArray<u8>) -> Cursor { Cursor { data: data, at: usize(0) } }
fn close(c: Cursor) -> unit { let Cursor { data, at } = c; release_heap(data) }
fn peek(c: ref<read,Cursor>) -> Option<u8> {
    let s = array_span(c@data); let at = read(c@at);
    if (at < len(s)) { Option<u8>::Some(read(element(s, at))) } else { Option<u8>::None }
}
fn step(c: ref<write,Cursor>) -> unit { let s = array_span(c@data); let at = read(c@at); if (at < len(s)) { store(c@at, at + usize(1)) } else { unit } }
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
// From C the input must be copied. In a program that is all Pank it is owned already.
export(c) fn sum_c(nonnull b: span<read,u8>) -> i64 {
    match try_heap_array<u8>(len(b)) { None => { i64(-2) }, Some(h) => {
        loan_write(h) { |w| let s = array_span(w); if (len(s) == len(b)) { copy_elements(s, b) } else { unit } };
        let c = cursor(h);
        let r = loan_write(c) { |w| sum(w) };
        close(c);
        r
    }, }
}
