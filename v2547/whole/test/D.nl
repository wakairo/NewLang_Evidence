export(c) fn t_quote(nonnull cstr s: span<read,u8>, nonnull out: span<write,u8>, nonnull used: ref<write,usize>) -> bool {
    match quote(s) {
        None => { false },
        Some(t) => {
            let Text { buf, used: n } = t;
            let ok = loan_read(buf) { |r| let from = array_span(r); if (n <= len(from)) { if (n <= len(out)) { copy_elements(subspan(out, usize(0), n), subspan(from, usize(0), n)); store(used, n); true } else { false } } else { false } };
            release_heap(buf); ok
        },
    }
}
