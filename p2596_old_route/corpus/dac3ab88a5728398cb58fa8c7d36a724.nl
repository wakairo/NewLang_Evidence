struct L { next: Option<ptr<L>>, k: u8 }
fn work(n: usize) -> unit {
let d = lifetime_domain(); 
match try_allocate_one<L>() {
None => {  finalize_domain(d); },
Some(g) => {
let OneBacking { allocation: aa, raw: ar } = g;
let sa = into_slot<L>(ar);
let a = loan_read(d) { |s| initialize(sa, L { next: Option<ptr<L>>::None, k: u8(1) }, s) };
match try_allocate_one<L>() {
None => { let ae = loan_exclusive_read(d) { |z| destroy(a, z) };
let af = erase_slot<L>(ae);
  finalize_domain(d); deallocate(aa, af); },
Some(h) => {
let OneBacking { allocation: ba, raw: br } = h;
let sb = into_slot<L>(br);
let b = loan_read(d) { |s| initialize(sb, L { next: Option<ptr<L>>::Some(a), k: u8(2) }, s) };
let x = loan_read(d) { |s| loop (c = Option<ptr<L>>::Some(b), n = u8(0)) { match c { None => { break n; }, Some(q) => { if (n < u8(9)) { let r = unchecked ref_from_ptr(read, q, s); let w = ref_from_ptr(write, a, s); match r@next { None => { unit }, Some(v) => { store(w@next, Option<ptr<L>>::None); let z = read(v); unit }, }; continue(read(r@next), n + u8(1)); } else { break n; } }, } } };
let be = loan_exclusive_read(d) { |z| destroy(b, z) };
let bf = erase_slot<L>(be);
let ae = loan_exclusive_read(d) { |z| destroy(a, z) };
let af = erase_slot<L>(ae);
 finalize_domain(d); deallocate(ba, bf); deallocate(aa, af);
},
}
},
}
}
fn main() -> unit { work(usize(1)); work(usize(3)); unit }
