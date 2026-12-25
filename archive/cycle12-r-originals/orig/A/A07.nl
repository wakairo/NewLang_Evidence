export(c) fn header_sum(nonnull header: ref<read,Array<u8,4>>) -> u16 {
    let s = array_span(header);
    let a = u16(read(element(s, usize(0))));
    let b = u16(read(element(s, usize(1))));
    let c = u16(read(element(s, usize(2))));
    let d = u16(read(element(s, usize(3))));
    let ab = a + b;
    let cd = c + d;
    ab + cd
}

export(c) fn reverse_words(nonnull words: ref<write,Array<u32,3>>) -> unit {
    let s = array_span(words);
    swap(element(s, usize(0)), element(s, usize(2)));
}

export(c) fn load_key(nonnull key: ref<write,Array<u8,4>>, nonnull source: span<read,u8>) -> bool {
    if (len(source) < usize(4)) { return false; } else { };
    let k = array_span(key);
    loop (i = usize(0)) {
        if (i < usize(4)) {
            store(element(k, i), read(element(source, i)));
            continue(i + usize(1));
        } else { return true; }
    }
}
