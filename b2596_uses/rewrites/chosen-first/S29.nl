fn drop_data(data: HeapArray<u8>) -> usize {
    let size = loan_read(data) { |r| let s = array_span(r); len(s) };
    release_heap(data);
    size
}
fn unpack(p: Parcel) -> usize {
    let Parcel { data: d, address: a, tries: t } = p;
    drop_data(d)
}
fn deliver_with_retry(carrier: ref<write,Carrier>, now: u32, p: Parcel) -> Option<usize> {
    if (now > u32(1000000)) { unpack(p); return Option<usize>::None; } else { };
    let second = match deliver(carrier, now, p) { Delivered(size) => { return Option<usize>::Some(size); }, Refused(x) => { x }, };
    let third = match deliver(carrier, now + u32(10), second) { Delivered(size) => { return Option<usize>::Some(size); }, Refused(x) => { x }, };
    let last = match deliver(carrier, now + u32(20), third) { Delivered(size) => { return Option<usize>::Some(size); }, Refused(x) => { x }, };
    unpack(last);
    Option<usize>::None
}
