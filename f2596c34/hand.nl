struct Letter { seal: u8, mark: u8 }
struct Claim { root: ptr<Letter>, room: Allocation, rule: LifetimeDomain, tag: u8 }
struct Box { a: HeapArray<u8>, b: HeapArray<u8>, t: u8 }
sum Cabinet { Vacant, Sealed(Claim), }
fn plain(h: HeapArray<u8>) -> HeapArray<u8> { h }
fn wrote(h: HeapArray<u8>) -> HeapArray<u8> { let g = h; loan_write(g) { |r| let s = array_span(r); if (usize(0) < len(s)) { store(element(s, usize(0)), u8(9)) } else { unit } }; g }
fn inner(c: Claim) -> Claim { let Claim { root, room, rule, tag } = c; loan_read(rule) { |s| let r = ref_from_ptr(write, root, s); store(r@seal, u8(7)) }; Claim { root: root, room: room, rule: rule, tag: tag } }
fn retag(c: Claim) -> Claim { let Claim { root, room, rule, tag } = c; Claim { root: root, room: room, rule: rule, tag: u8(9) } }
fn tagw(c: Claim) -> Claim { let d = c; loan_write(d) { |r| store(r@tag, u8(9)) }; d }
fn turned(b: Box) -> Box { let Box { a, b: q, t } = b; Box { a: q, b: a, t: t } }
fn boxw(b: Box) -> Box { let d = b; loan_write(d) { |r| store(r@t, u8(9)) }; d }
fn pick(x: HeapArray<u8>, y: HeapArray<u8>, p: bool) -> HeapArray<u8> { if (p) { release_heap(y); x } else { release_heap(x); y } }
fn first(x: HeapArray<u8>, y: HeapArray<u8>) -> HeapArray<u8> { release_heap(y); x }
fn early(x: HeapArray<u8>, y: HeapArray<u8>, p: bool) -> HeapArray<u8> { if (p) { release_heap(y); return x; } else { unit }; release_heap(x); y }
fn round(x: HeapArray<u8>) -> HeapArray<u8> { loop (k = x, i = u8(0)) { if (i < u8(3)) { continue(k, i + u8(1)); } else { break k; } } }
fn empt(c: Cabinet) -> Cabinet { match c { Vacant => { Cabinet::Vacant }, Sealed(k) => { Cabinet::Sealed(retag(k)) }, } }
