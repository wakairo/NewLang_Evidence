export(c) fn split_seconds(total: u32, nonnull minutes: ref<write,u32>, nonnull seconds: ref<write,u32>) -> unit {
    store(minutes, total / u32(60));
    store(seconds, total % u32(60));
}

export(c) fn safe_divide(n: i32, d: i32, nonnull quotient: ref<write,i32>) -> bool {
    if (d == i32(0)) { return false; } else { };
    if (d == i32(-1)) {
        if (n == i32(-2147483648)) { return false; } else { };
        store(quotient, n / d);
        true
    } else {
        store(quotient, n / d);
        true
    }
}

export(c) fn bump(nonnull counter: ref<write,u8>, nonnull step: ref<read,u8>) -> bool {
    let c = read(counter);
    let s = read(step);
    let a = u16(c);
    let b = u16(s);
    let wide = a + b;
    if (wide <= u16(255)) {
        store(counter, u8(wide));
        true
    } else { false }
}
