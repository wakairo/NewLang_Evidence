struct S { a: u8, b: u8 }
struct N { k: u8 }
fn f(p: ptr<N>, s: ref<read,LifetimeDomain>) -> u8 { let r = ref_from_ptr(read, p, s); read(r@k) }
fn fw(p: ptr<N>, s: ref<read,LifetimeDomain>) -> u8 { let r = ref_from_ptr(write, p, s); store(r@k, u8(9)); read(r@k) }

export(c) fn go(i: usize, c: bool) -> u8 { let d = lifetime_domain(); let r = match try_allocate_one<N>() { None => { u8(0) }, Some(gz) => { let OneBacking { allocation: mz, raw: rz } = gz; let sz = into_slot<N>(rz); let z = loan_read(d) { |s| initialize(sz, N { k: u8(3) }, s) }; let wz = match try_allocate_one<N>() { None => { u8(0) }, Some(gy) => { let OneBacking { allocation: my, raw: ry } = gy; let sy = into_slot<N>(ry); let y = loan_read(d) { |s| initialize(sy, N { k: u8(2) }, s) }; let wy = loan_read(d) { |s| let q = if (c) { z } else { y }; let v = fw(q, s); let r = ref_from_ptr(read, z, s); let a = read(r@k); if (a <= u8(9)) { a + u8(246) } else { u8(0) } }; let ey = loan_exclusive_read(d) { |k| destroy(y, k) }; deallocate(my, erase_slot<N>(ey)); wy }, }; let ez = loan_exclusive_read(d) { |k| destroy(z, k) }; deallocate(mz, erase_slot<N>(ez)); wz }, }; finalize_domain(d); r }
