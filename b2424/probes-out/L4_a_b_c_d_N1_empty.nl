struct Node { a: Option<ptr<Node>>, b: Option<ptr<Node>>, c: Option<ptr<Node>>, d: Option<ptr<Node>>, payload: u8 }

fn main() -> unit {
match try_allocate_one<Node>() { None => { unit }, Some(g0) => {
let life = lifetime_domain();
let OneBacking { allocation, raw } = g0; let al0 = allocation; let v0 = into_slot<Node>(raw);
let p0 = loan_read(life) { |s| initialize(v0, Node { a: Option<ptr<Node>>::None, b: Option<ptr<Node>>::None, c: Option<ptr<Node>>::None, d: Option<ptr<Node>>::None, payload: u8(1) }, s) };

let e0 = loan_exclusive_read(life) { |z| destroy(p0, z) }; let f0 = erase_slot<Node>(e0); deallocate(al0, f0);
finalize_domain(life); unit }, }
}
