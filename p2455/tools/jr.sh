. /tmp/w/pre.sh
FE='let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let r = erase_slot<Node>(e); deallocate(allocation, r); finalize_domain(d);'
RE='let e1 = loan_exclusive_read(d) { |z| destroy(p, z) }; let p2 = loan_read(d) { |s| initialize(e1, Node { p: u8(5), q: usize(1) }, s) }; let e = loan_exclusive_read(d) { |z| destroy(p2, z) }; let r = erase_slot<Node>(e); deallocate(allocation, r); finalize_domain(d);'
w jr1 Node "$N" "if (t == u8(0)) { $FE } else { $RE };"
w jr2 Node "$N" "if (t == u8(0)) { $RE } else { $RE };"
RU='let e1 = loan_exclusive_read(d) { |z| destroy(p, z) }; let p2 = loan_read(d) { |s| initialize(e1, u8(5), s) }; let e = loan_exclusive_read(d) { |z| destroy(p2, z) }; let r = erase_slot<u8>(e); deallocate(allocation, r); finalize_domain(d);'
FU='let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let r = erase_slot<u8>(e); deallocate(allocation, r); finalize_domain(d);'
w jr3 u8 "u8(3)" "if (t == u8(0)) { $FU } else { $RU };"
w jr4 u8 "u8(3)" "if (t == u8(0)) { $RU } else { $RU };"
