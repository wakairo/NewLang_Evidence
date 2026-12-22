fn touch(r: ref<write, u8>) -> u8 { replace(r, u8(5)) }
fn run() -> u8 { match try_allocate_one<u8>() { None => { u8(0) }, Some(grant) => {
 let OneBacking { allocation, raw } = grant; let empty = into_slot<u8>(raw); let life = lifetime_domain();
 let p = loan_read(life) { |s| initialize(empty, u8(2), s) };
 let seen = loan_read(life) { |s| let r = ref_from_ptr(write, p, s); touch(r) };
 let vacant = loan_exclusive_read(life) { |e| destroy(p, e) }; let full = erase_slot<u8>(vacant); finalize_domain(life); deallocate(allocation, full); seen }, } }
fn main() -> unit { let d = run(); assert(d == u8(2)); unit }
