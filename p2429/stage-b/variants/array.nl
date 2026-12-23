struct Node { nx: Option<ptr<Node>>, d: Array<u8, 4> }
fn main() -> unit {
match try_allocate_one<Node>() { None => { unit }, Some(g0) => {
let d = lifetime_domain();
let OneBacking { allocation, raw } = g0; let a0 = allocation; let s0 = into_slot<Node>(raw);
let p0 = loan_read(d) { |s| initialize(s0, Node { nx: Option<ptr<Node>>::None, d: Array<u8, 4>{u8(1), u8(2), u8(3), u8(4)} }, s) };

let e0 = loan_exclusive_read(d) { |z| destroy(p0, z) }; let r0 = erase_slot<Node>(e0); deallocate(a0, r0);
finalize_domain(d); unit }, }
}
