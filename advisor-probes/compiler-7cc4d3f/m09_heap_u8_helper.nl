fn touch(r: ref<read,u8>) -> u8 { read(r) }
fn run() -> u8 { match try_allocate_one<u8>() { None => { u8(0) }, Some(grant) => {
 let OneBacking { allocation, raw } = grant; let empty = into_slot<u8>(raw); let life = lifetime_domain();
 let p = loan_read(life) { |stable| initialize(empty, u8(1), stable) };
 let seen = loan_read(life) { |stable| let r = ref_from_ptr(read, p, stable); touch(r) };
 let vacant = loan_exclusive_read(life) { |ending| destroy(p, ending) }; let full = erase_slot<u8>(vacant); finalize_domain(life); deallocate(allocation, full); seen }, } }
fn main() -> unit { let d = run(); unit }
