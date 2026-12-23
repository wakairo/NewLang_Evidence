. ./t.sh
S='struct Node { p: u8, q: usize } '
w(){ # name, type, value, body-after-p (has p,d,allocation)
 t $1 "$S fn main() -> unit { let t = u8(0); match try_allocate_one<$2>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; let d = lifetime_domain(); let s0 = into_slot<$2>(raw); let p = loan_read(d) { |s| initialize(s0, $3, s) }; $4 unit }, }; unit }"; }
END='let r = erase_slot<Node>(e); deallocate(allocation, r); finalize_domain(d);'
N='Node { p: u8(3), q: usize(4) }'
w k_u8 u8 'u8(7)' 'let e = loan_exclusive_read(d) { |z| let (old, empty) = take(p, z); assert(old == u8(7)); loan_write(t) { |r| store(r, old) }; empty }; assert(t == u8(7)); let r = erase_slot<u8>(e); deallocate(allocation, r); finalize_domain(d);'
w k_us usize 'usize(7)' 'let e = loan_exclusive_read(d) { |z| let (old, empty) = take(p, z); assert(old == usize(7)); empty }; let r = erase_slot<usize>(e); deallocate(allocation, r); finalize_domain(d);'
w k_wr Node "$N" 'loan_read(d) { |s| let x = ref_from_ptr(write, p, s); store(x@p, u8(9)); unit }; let e = loan_exclusive_read(d) { |z| let (old, empty) = take(p, z); let v = old@p; assert(v == u8(9)); empty };'"$END"
w k_all Node "$N" "let e = loan_exclusive_read(d) { |z| let (old, empty) = take(p, z); let r = erase_slot<Node>(empty); deallocate(allocation, r); let v = old@p; assert(v == u8(3)) }; finalize_domain(d);"
w k_loan Node "$N" "let e = loan_exclusive_read(d) { |z| let (old, empty) = take(p, z); loan_write(old) { |x| store(x@p, u8(8)) }; let v = old@p; assert(v == u8(8)); let w = old; let y = w@p; assert(y == u8(8)); empty };$END"
w k_if Node "$N" "let e = loan_exclusive_read(d) { |z| if (t == u8(0)) { let (old, empty) = take(p, z); empty } else { destroy(p, z) } };$END"
w k_ifv Node "$N" "let f = t == u8(0); let e = loan_exclusive_read(d) { |z| let (old, empty) = take(p, z); let v = if (f) { old@p } else { u8(1) }; assert(v == u8(3)); empty };$END"
w k_order Node "$N" "let e = loan_exclusive_read(d) { |z| let (old, empty) = take(p, z); let (a, b) = take(p, z); empty };$END"
echo; echo negatives
w g_reuse Node "$N" "let e = loan_exclusive_read(d) { |z| let (old, empty) = take(p, z); empty }; let v = loan_read(d) { |s| let x = ref_from_ptr(read, p, s); read(x@p) };$END"
w g_leak Node "$N" "loan_exclusive_read(d) { |z| let (old, empty) = take(p, z); unit }; finalize_domain(d);"
w g_erase2 Node "$N" "let e = loan_exclusive_read(d) { |z| let (old, empty) = take(p, z); let r = erase_slot<Node>(empty); deallocate(allocation, r); empty };$END"
w g_des Node "$N" "let e = loan_exclusive_read(d) { |z| let (old, empty) = take(p, z); let x = destroy(p, z); empty };$END"
w g_shared Node "$N" "let e = loan_read(d) { |z| let (old, empty) = take(p, z); empty };$END"
w g_dom Node "$N" "let d2 = lifetime_domain(); let e = loan_exclusive_read(d2) { |z| let (old, empty) = take(p, z); empty }; finalize_domain(d2);$END"
w g_one Node "$N" "let e = loan_exclusive_read(d) { |z| let old = take(p, z); unit };$END"
w g_three Node "$N" "let e = loan_exclusive_read(d) { |z| let (old, empty, x) = take(p, z); empty };$END"
w g_dup Node "$N" "let e = loan_exclusive_read(d) { |z| let (old, old) = take(p, z); old };$END"
w g_shadow Node "$N" "let e = loan_exclusive_read(d) { |z| let (p, empty) = take(p, z); empty };$END"
w g_stmt Node "$N" "let e = loan_exclusive_read(d) { |z| take(p, z); unit };$END"
w g_tail Node "$N" "let (old, e) = loan_exclusive_read(d) { |z| take(p, z) };$END"
w g_blk Node "$N" "let e = loan_exclusive_read(d) { |z| let (old, empty) = { take(p, z) }; empty };$END"
w g_ift Node "$N" "let e = loan_exclusive_read(d) { |z| let (old, empty) = if (t == u8(0)) { take(p, z) } else { take(p, z) }; empty };$END"
w g_arg Node "$N" "let e = loan_exclusive_read(d) { |z| erase_slot<Node>(take(p, z)) }; deallocate(allocation, e); finalize_domain(d);"
w g_nonc Node "$N" "let e = loan_exclusive_read(d) { |z| let (old, empty) = u8(3); empty };$END"
w g_name Node "$N" "let take = u8(3); let e = loan_exclusive_read(d) { |z| let (old, empty) = take(p, z); empty };$END"
w g_ref Node "$N" "let e = loan_exclusive_read(d) { |z| let x = ref_from_ptr(read, p, z); let (old, empty) = take(p, z); let v = read(x@p); empty };$END"
w g_ptr2 Node "$N" "let q = p; let e = loan_exclusive_read(d) { |z| let (old, empty) = take(p, z); empty }; let v = loan_read(d) { |s| let x = ref_from_ptr(read, q, s); read(x@p) };$END"
w g_wild Node "$N" "let e = loan_exclusive_read(d) { |z| let (_, empty) = take(p, z); empty };$END"
echo; echo refill
T='let Pr { v, e } = loan'
w r_1 Node "$N" "let e1 = loan_exclusive_read(d) { |z| let (old, empty) = take(p, z); let v = old@p; loan_write(t) { |r| store(r, v) }; empty }; let p2 = loan_read(d) { |s| initialize(e1, Node { p: t, q: usize(1) }, s) }; let v = loan_read(d) { |s| let x = ref_from_ptr(read, p2, s); read(x@p) }; assert(v == u8(3)); let e = loan_exclusive_read(d) { |z| let (o, m) = take(p2, z); m };$END"
w r_2 Node "$N" "let e = loan_exclusive_read(d) { |z| let (old, empty) = take(p, z); empty }; let a = loan_read(d) { |s| initialize(e, $N, s) }; let b = loan_read(d) { |s| initialize(e, $N, s) }; unit;"
w r_3 Node "$N" "let e = loan_exclusive_read(d) { |z| let (old, empty) = take(p, z); empty }; let a = loan_read(d) { |s| initialize(e, $N, s) }; let v = loan_read(d) { |s| let x = ref_from_ptr(read, p, s); read(x@p) }; unit;"
w r_loop Node "$N" "loop(k = usize(0)) { if (k < usize(3)) { continue(k + usize(1)); } else { let e = loan_exclusive_read(d) { |z| let (old, empty) = take(p, z); empty }; $END break unit; } };"
w r_loop1 Node "$N" "loop(k = usize(0)) { if (k < usize(3)) { let e = loan_exclusive_read(d) { |z| let (old, empty) = take(p, z); empty }; $END break unit; } else { break unit; } };"
w r_loop2 Node "$N" "loop(k = usize(0)) { if (k < usize(3)) { let e = loan_exclusive_read(d) { |z| let (old, empty) = take(p, z); empty }; $END continue(k + usize(1)); } else { break unit; } };"
w r_inl Node "$N" "let e = loan_exclusive_read(d) { |z| let (old, empty) = take(p, z); let k = loop(k = u8(0)) { let v = old@p; if (k < v) { continue(k + u8(1)); } else { break k; } }; assert(k == u8(3)); empty };$END"
