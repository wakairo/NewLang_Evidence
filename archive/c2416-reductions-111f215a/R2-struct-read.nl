struct C { v: u8 }
fn touch(r: ref<read, C>) -> u8 { let c = read(r); c@v }
fn run() -> u8 { match try_allocate_one<C>() { None => { u8(0) }, Some(grant) => {
 let OneBacking { allocation, raw } = grant; let empty = into_slot<C>(raw); let life = lifetime_domain();
 let p = loan_read(life) { |s| initialize(empty, C { v: u8(2) }, s) };
 let seen = loan_read(life) { |s| let r = ref_from_ptr(read, p, s); touch(r) };
 let vacant = loan_exclusive_read(life) { |e| destroy(p, e) }; let full = erase_slot<C>(vacant); finalize_domain(life); deallocate(allocation, full); seen }, } }
fn main() -> unit { let d = run(); assert(d == u8(2)); unit }
