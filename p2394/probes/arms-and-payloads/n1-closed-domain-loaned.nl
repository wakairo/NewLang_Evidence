struct Counter { amount: u8 }
fn trial() -> u8 { match try_allocate_one<Counter>() { None => { u8(0) }, Some(first) => {
 let OneBacking { allocation, raw } = first; let a1 = allocation; let e1 = into_slot<Counter>(raw); let life1 = lifetime_domain();
 let p1 = loan_read(life1) { |stable| initialize(e1, Counter { amount: u8(7) }, stable) };
 loan_read(life1) { |stable| let r = ref_from_ptr(read, p1, stable);
  match try_allocate_one<u16>() { None => { let x1 = loan_exclusive_read(life1) { |ending| destroy(p1, ending) }; let f1 = erase_slot<Counter>(x1); finalize_domain(life1); deallocate(a1, f1); u8(1) },
   Some(second) => { let OneBacking { allocation, raw } = second; deallocate(allocation, raw); let x1 = loan_exclusive_read(life1) { |ending| destroy(p1, ending) }; let f1 = erase_slot<Counter>(x1); finalize_domain(life1); deallocate(a1, f1); u8(2) }, } } }, } }
fn main() -> unit { let v = trial(); assert(v == u8(2)); unit }
