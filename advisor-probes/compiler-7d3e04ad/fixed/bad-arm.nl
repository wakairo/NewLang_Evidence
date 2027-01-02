struct N { k: u8, next: Option<ptr<N>> }
fn f0(p: ptr<N>, q: ptr<N>, e: bool, s: ref<read,LifetimeDomain>) -> unit { if (e) { let w5 = ref_from_ptr(write, q, s); let o5 = replace(w5@next, Option<ptr<N>>::Some(p)); unit } else { unit }; match { let r7 = ref_from_ptr(read, q, s); read(r7@next) } { None => { unit }, Some(n7) => { let w8 = ref_from_ptr(write, n7, s); store(w8@k, u8(5)); unit }, }; unit }
fn getk(a: ptr<N>, s: ref<read,LifetimeDomain>) -> u8 { let r = ref_from_ptr(read, a, s); read(r@k) }
export(c) fn go(c0: bool) -> u8 { let dm = lifetime_domain(); let out = match try_allocate_one<N>() { None => { u8(0) }, Some(ga) => { let OneBacking { allocation: ma, raw: wa } = ga; let ea = into_slot<N>(wa); let a = loan_read(dm) { |s| initialize(ea, N { k: u8(1), next: Option<ptr<N>>::None }, s) };
match try_allocate_one<N>() { None => { let za = loan_exclusive_read(dm) { |x| destroy(a, x) }; deallocate(ma, erase_slot<N>(za)); u8(0) }, Some(gb) => { let OneBacking { allocation: mb, raw: wb } = gb; let eb = into_slot<N>(wb); let b = loan_read(dm) { |s| initialize(eb, N { k: u8(1), next: Option<ptr<N>>::None }, s) };
loan_read(dm) { |s| f0(a, b, c0, s); unit };
let k1 = loan_read(dm) { |s| let r = ref_from_ptr(read, a, s); read(r@k) }; let t1 = Array<u8,4> { u8(1), u8(2), u8(3), u8(4) }; let u = loan_read(t1) { |z| read(element(array_span(z), usize(k1))) };
let za = loan_exclusive_read(dm) { |x| destroy(a, x) }; deallocate(ma, erase_slot<N>(za)); let zb = loan_exclusive_read(dm) { |x| destroy(b, x) }; deallocate(mb, erase_slot<N>(zb)); u }, } }, }; finalize_domain(dm); out }
fn main() -> unit { unit }
