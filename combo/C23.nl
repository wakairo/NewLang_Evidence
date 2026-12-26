extern(c, struct handle_s) type Handle;
unchecked extern(c, handle_store) fn put_all(h: ref<write,Handle>, s: span<read,u8>) -> usize;
unchecked extern(c, handle_total) fn sum_all(h: ref<read,Handle>) -> u32;
sum Sent { Kept(usize), Lost(usize), }
fn send(h: ref<write,Handle>, s: span<read,u8>) -> Sent {
    let n = put_all(h, s);
    if (n == len(s)) { Sent::Kept(n) } else { Sent::Lost(n) }
}
export(c) fn store_all(nonnull h: ref<write,Handle>, nonnull s: span<read,u8>, nonnull out: ref<write,u32>) -> bool {
    let r = send(h, s);
    store(out, sum_all(h));
    match r {
        Kept(n) => { true },
        Lost(n) => { false },
    }
}
