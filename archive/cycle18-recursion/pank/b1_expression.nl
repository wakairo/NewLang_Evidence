// The value of an expression with + - * / and brackets, in whole numbers.
struct Reader { at: usize, failed: bool }

fn peek(s: span<read,u8>, r: ref<write,Reader>) -> u8 {
    let at = read(r@at);
    if (at < len(s)) { read(element(s, at)) } else { u8(0) }
}
fn step(s: span<read,u8>, r: ref<write,Reader>) -> unit {
    let at = read(r@at);
    if (at < len(s)) { store(r@at, at + usize(1)); } else { unit }
}
fn spaces(s: span<read,u8>, r: ref<write,Reader>) -> unit {
    loop () {
        if (peek(s, r) != u8(32)) { return unit; } else { unit };
        step(s, r);
        continue();
    }
}
fn fail(r: ref<write,Reader>) -> i64 { store(r@failed, true); i64(0) }

// ---- Arithmetic that fails when the result does not fit
fn plus(r: ref<write,Reader>, a: i64, b: i64) -> i64 {
    if (b >= i64(0)) {
        if (a > { i64(9223372036854775807) - b }) { fail(r) } else { a + b }
    } else {
        if (a < { i64(-9223372036854775808) - b }) { fail(r) } else { a + b }
    }
}
fn negative(r: ref<write,Reader>, a: i64) -> i64 {
    if (a == i64(-9223372036854775808)) { fail(r) } else { i64(0) - a }
}
fn times(r: ref<write,Reader>, a: i64, b: i64) -> i64 {
    if (a < i64(-3000000000) || a > i64(3000000000) || b < i64(-3000000000) || b > i64(3000000000)) { fail(r) } else { a * b }
}
fn divided(r: ref<write,Reader>, a: i64, b: i64) -> i64 {
    if (b == i64(0)) { return fail(r); } else { unit };
    if (b == i64(-1)) { return negative(r, a); } else { unit };
    a / b
}

// ---- The grammar
fn number(s: span<read,u8>, r: ref<write,Reader>) -> i64 {
    let first = peek(s, r);
    if (first < u8(48) || first > u8(57)) { return fail(r); } else { unit };
    loop (v = i64(0)) {
        let c = peek(s, r);
        if (c < u8(48) || c > u8(57)) { return v; } else { unit };
        if (v < i64(0) || v > i64(100000000000000000)) { return fail(r); } else { unit };
        step(s, r);
        continue({ v * i64(10) } + i64(c - u8(48)));
    }
}
fn factor(s: span<read,u8>, r: ref<write,Reader>) -> i64 {
    spaces(s, r);
    let c = peek(s, r);
    if (c == u8(45)) {
        step(s, r);
        let v = factor(s, r);
        return negative(r, v);
    } else { unit };
    if (c != u8(40)) { return number(s, r); } else { unit };
    step(s, r);
    let v = sum(s, r);
    spaces(s, r);
    if (peek(s, r) != u8(41)) { return fail(r); } else { unit };
    step(s, r);
    v
}
fn product(s: span<read,u8>, r: ref<write,Reader>) -> i64 {
    let first = factor(s, r);
    loop (v = first) {
        spaces(s, r);
        let c = peek(s, r);
        if (c != u8(42) && c != u8(47)) { return v; } else { unit };
        step(s, r);
        let right = factor(s, r);
        continue(if (c == u8(42)) { times(r, v, right) } else { divided(r, v, right) });
    }
}
fn sum(s: span<read,u8>, r: ref<write,Reader>) -> i64 {
    let first = product(s, r);
    loop (v = first) {
        spaces(s, r);
        let c = peek(s, r);
        if (c != u8(43) && c != u8(45)) { return v; } else { unit };
        step(s, r);
        let right = product(s, r);
        continue(if (c == u8(43)) { plus(r, v, right) } else { plus(r, v, negative(r, right)) });
    }
}

export(c) fn evaluate(nonnull s: span<read,u8>, nonnull result: ref<write,i64>) -> bool {
    let reader = Reader { at: usize(0), failed: false };
    loan_write(reader) { |r|
        let v = sum(s, r);
        spaces(s, r);
        if (read(r@failed) || read(r@at) < len(s)) { false } else { store(result, v); true }
    }
}
