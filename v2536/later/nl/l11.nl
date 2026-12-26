// Curl_cookie_add の空白を削る所。3つの版で同じ
fn blank(c: u8) -> bool { if (c == u8(32)) { true } else { c == u8(9) } }
export(c) fn trim_end(nonnull s: span<write,u8>, n: usize) -> usize {
    let size = len(s);
    assert(n < size);
    loop (k = n) {
        if (k > usize(0)) {
            if (k < size) {
                let i = k - usize(1);
                if (blank(read(element(s, i)))) { store(element(s, i), u8(0)); continue(i); } else { return k; }
            } else { return k; }
        } else { return usize(0); }
    }
}
export(c) fn skip_front(nonnull cstr s: span<read,u8>) -> usize {
    loop (i = usize(0)) {
        if (i < len(s)) { if (blank(read(element(s, i)))) { continue(i + usize(1)); } else { return i; } } else { return i; }
    }
}
