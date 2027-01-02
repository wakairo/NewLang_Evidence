fn f(p: ptr<u32>, d: ref<read,LifetimeDomain>) -> u32 { let r = ref_from_ptr(read, p, d); read(r) }
fn main() -> unit { let x = u32(7); let p = loan_read(x) { |r| ptr_from_ref(r) }; let life = lifetime_domain(); let v = loan_read(life) { |d| f(p, d) }; end_lifetime_domain(life); unit }
