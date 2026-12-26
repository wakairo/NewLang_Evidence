// seturl の写し。3つの版で同じ。rest は、schemeとスラッシュの後
fn ends(c: u8) -> bool { if (c == u8(47)) { return true; } else { unit }; if (c == u8(63)) { return true; } else { unit }; c == u8(35) }
export(c) fn split_host(nonnull host: span<write,u8>, nonnull path: span<write,u8>, nonnull cstr rest: span<read,u8>) -> usize {
    let n = len(rest);
    let a = len(host); let b = len(path);
    assert(n < a); assert(n < b);
    let h = loop (i = usize(0)) { if (i < n) { if (ends(read(element(rest, i)))) { break i; } else { continue(i + usize(1)); } } else { break n; } };
    assert(h <= n);
    copy_elements(subspan(host, usize(0), h), subspan(rest, usize(0), h));
    store(element(host, h), u8(0));
    let p = n - h;
    copy_elements(subspan(path, usize(0), p), subspan(rest, h, p));
    store(element(path, p), u8(0));
    h
}
