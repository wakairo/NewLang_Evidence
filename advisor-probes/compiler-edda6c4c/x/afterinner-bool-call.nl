struct T { a: u8, b: usize }
sum S { A, B(u8) }
fn mk(a: u8) -> T { T { a: a, b: usize(1) } }
fn ms(a: u8) -> S { if (a < u8(3)) { S::B(a) } else { S::A } }
fn once(v: u32) -> u32 { match try_allocate_one<u32>() { None => { u32(0) }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); v }, } }
fn f(n: usize, x: u8) -> unit { match try_allocate_one<u32>() { None => { unit }, Some(g9) => { let OneBacking { allocation, raw } = g9; let a9 = allocation; let s9 = into_slot<u32>(raw); let d9 = lifetime_domain(); let p9 = loan_read(d9) { |z| initialize(s9, u32(4), z) }; match try_allocate_one<u32>() { None => { unit }, Some(g8) => { let OneBacking { allocation, raw } = g8; let a8 = allocation; let s8 = into_slot<u32>(raw); let d8 = lifetime_domain(); let p8 = loan_read(d8) { |z| initialize(s8, u32(5), z) };  let e8 = loan_exclusive_read(d8) { |z| destroy(p8, z) }; let k8 = erase_slot<u32>(e8); finalize_domain(d8); deallocate(a8, k8); unit }, }; loop (i = usize(0), t = n < usize(9)) { if (i < n) { let c = once(u32(1)); continue(i + usize(1), t); } else { break unit; } }; let e9 = loan_exclusive_read(d9) { |z| destroy(p9, z) }; let k9 = erase_slot<u32>(e9); finalize_domain(d9); deallocate(a9, k9); unit }, }; unit }
fn main() -> unit { f(usize(0), u8(1)); f(usize(1), u8(5)); f(usize(3), u8(1)); unit }
