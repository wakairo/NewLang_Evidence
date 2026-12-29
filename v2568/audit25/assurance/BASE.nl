struct LedgerRow {
    visits: usize,
    bound: usize,
    seal: usize,
}

fn store_active(row: ref<write,LedgerRow>, value: usize) -> unit {
    store(row@visits, value);
}

fn relay(row: ref<write,LedgerRow>, value: usize) -> unit {
    store_active(row, value);
}

export(c) fn inspect(nonnull values: span<read,u8>, index: usize, requested: usize) -> u8 {
    if (len(values) < usize(6) || requested > usize(6)) { return u8(255); } else { };
    let row = LedgerRow { visits: usize(0), bound: usize(6), seal: usize(7) };
    let previous = loan_read(row) { |r| read(r@bound) };
    if (index >= previous || index >= usize(3)) { return u8(255); } else { };
    loan_write(row) { |r| relay(r, requested) };
    let active_count = loan_read(row) { |r| read(r@bound) };
    let active = subspan(values, usize(0), active_count);
    read(element(active, index))
}

export(c) fn witness_bound(value: usize) -> usize {
    let row = LedgerRow { visits: usize(0), bound: usize(6), seal: usize(7) };
    loan_write(row) { |r| relay(r, value) };
    loan_read(row) { |r| read(r@bound) }
}
