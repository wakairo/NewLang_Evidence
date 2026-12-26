struct Buf { data: HeapArray<u8>, used: usize }
sum Got { Ok(Buf), Full(Buf), }
fn push(b: Buf, c: u8) -> Got {
    let Buf { data, used } = b;
    let cap = loan_read(data) { |r| len(array_span(r)) };
    if (used < cap) {
        loan_write(data) { |r| store(element(array_span(r), used), c); };
        return Got::Ok(Buf { data: data, used: used + usize(1) });
    } else { unit };
    if (cap > usize(1000000)) { return Got::Full(Buf { data: data, used: used }); } else { unit };
    let want = cap + cap + usize(8);
    match try_heap_array<u8>(want) {
        None => { Got::Full(Buf { data: data, used: used }) },
        Some(n) => {
            loan_write(n) { |w| loan_read(data) { |r| copy_elements(subspan(array_span(w), usize(0), cap), array_span(r)); }; };
            loan_write(n) { |w| store(element(array_span(w), cap), c); };
            release_heap(data);
            Got::Ok(Buf { data: n, used: cap + usize(1) })
        },
    }
}
export(c) fn go(nonnull s: span<read,u8>) -> usize {
    match try_heap_array<u8>(usize(1)) { None => { usize(0) }, Some(h) => {
        match push(Buf { data: h, used: usize(0) }, u8(1)) {
            Full(b) => { let Buf { data, used } = b; release_heap(data); usize(99) },
            Ok(b) => { match push(b, u8(2)) {
                Full(c) => { let Buf { data, used } = c; release_heap(data); usize(98) },
                Ok(c) => { let Buf { data, used } = c; let v = loan_read(data) { |r| len(array_span(r)) }; release_heap(data); v + used },
            } },
        }
    }, }
}
