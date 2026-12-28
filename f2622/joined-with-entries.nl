struct L { next: Option<ptr<L>>, k: u8 }
fn put(w: ref<write,u8>, r: ref<read,u8>) -> u8 { let i = read(r); if (i < u8(2)) { store(w, u8(9)); u8(1) - read(r) } else { u8(0) } }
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
let p = if (n < usize(2)) { a } else { b }; let x = loan_read(d) { |s| let r = unchecked ref_from_ptr(read, p, s); let w = ref_from_ptr(write, a, s); store(w@k, u8(1)); let j = put(w@k, r@k); u8(0) };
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
