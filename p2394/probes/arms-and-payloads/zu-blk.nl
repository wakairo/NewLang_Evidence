fn work() -> unit { match try_allocate_one<unit>() { None => { unit }, Some(grant2) => {
 let OneBacking { allocation, raw } = grant2; let second = allocation; let empty2 = into_slot<unit>(raw); let life2 = lifetime_domain();
 let p2 = loan_read(life2) { |stable| initialize(empty2, unit, stable) };
 let o = loan_read(life2) { |s| let a = ref_from_ptr(write, p2, s); let k = { store(a, unit) }; replace(a, k) };
 let e2 = loan_exclusive_read(life2) { |ending| destroy(p2, ending) }; let f2 = erase_slot<unit>(e2); finalize_domain(life2); deallocate(second, f2); unit }, } }
fn main() -> unit { work(); unit }
