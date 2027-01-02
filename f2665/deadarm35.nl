struct Node { seal: u8, next: Option<ptr<Node>> }
fn peek(z: ptr<Node>, d: ref<read,LifetimeDomain>) -> u8 { let a = ref_from_ptr(read, z, d); match read(a@next) { None => { u8(1) }, Some(y) => { let b = ref_from_ptr(read, y, d); read(b@seal) }, } }
fn may(m: Option<ptr<Node>>, d: ref<read,LifetimeDomain>) -> u8 { match m { None => { u8(1) }, Some(z) => { peek(z, d) }, } }
fn none(d: ref<read,LifetimeDomain>) -> u8 { may(Option<ptr<Node>>::None, d) }
fn own(d: LifetimeDomain) -> LifetimeDomain { let v = loan_read(d) { |s| may(Option<ptr<Node>>::None, s) }; d }
export(c) fn go(c: bool) -> u8 { let d = lifetime_domain(); let o = loan_read(d) { |s| none(s) }; finalize_domain(d); o }
fn main() -> unit { unit }
