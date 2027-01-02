struct Message { code: u8 }
fn tag(source: addr, value: Message) -> u8 {
    value@code
}
fn main() -> unit { match try_allocate_one<u8>() { None => { unit }, Some(g) => { let OneBacking { allocation: m, raw: r } = g; let l = lifetime_domain(); let s = into_slot<u8>(r); let p = loan_read(l) { |d| initialize(s, u8(1), d) }; let z = tag(addr(p), Message { code: u8(1) }); let e = loan_exclusive_read(l) { |x| destroy(p, x) }; deallocate(m, erase_slot<u8>(e)); finalize_domain(l) }, } }
