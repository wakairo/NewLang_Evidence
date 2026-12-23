. /tmp/w/pre.sh
FU='let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let r = erase_slot<u8>(e); deallocate(allocation, r); finalize_domain(d);'
RU='let e1 = loan_exclusive_read(d) { |z| destroy(p, z) }; let p2 = loan_read(d) { |s| initialize(e1, u8(5), s) }; let e = loan_exclusive_read(d) { |z| destroy(p2, z) }; let r = erase_slot<u8>(e); deallocate(allocation, r); finalize_domain(d);'
W='loan_read(d) { |s| let x = ref_from_ptr(write, p, s); store(x, u8(4)) };'
AL='match try_allocate_one<u8>() { None => { WW unit }, Some(h) => { let OneBacking { allocation, raw } = h; deallocate(allocation, raw); unit }, };'
w jm1 u8 "u8(3)" "${AL/WW/$W} $FU"
w jm2 u8 "u8(3)" "${AL/WW/$W} $RU"
w jm3 u8 "u8(3)" "if (t == u8(0)) { $W unit } else { unit }; $RU"
w jm4 u8 "u8(3)" "let c = Option<u8>::Some(u8(1)); match c { None => { $W unit }, Some(v) => { unit }, }; $RU"
