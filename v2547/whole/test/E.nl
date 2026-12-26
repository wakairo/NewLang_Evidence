export(c) fn t_table(nonnull to: span<write,u8>, nonnull table: span<read,u32>) -> usize {
    match write_table(table) {
        None => { usize(0) },
        Some(t) => {
            let Text { buf, used } = t;
            let n = loan_read(buf) { |r| let from = array_span(r); if (used <= len(from)) { if (used <= len(to)) { copy_elements(subspan(to, usize(0), used), subspan(from, usize(0), used)); used } else { usize(0) } } else { usize(0) } };
            release_heap(buf); n
        },
    }
}
