sum Msg { Num(u8), Empty, }
fn put(p: ref<write,u8>, v: u8) -> unit { store(p, v) }
fn upd(m: ref<write,Msg>, c: bool) -> u8 { match m { Num(p) => { put(p, u8(5)); if (c) { return u8(1); } else { put(p, u8(6)); u8(2) } }, Empty => { u8(3) }, } }
fn num(m: ref<read,Msg>) -> u8 { match m { Num(p) => { return read(p); }, Empty => { u8(0) }, } }
fn main() -> unit {
    let a = Msg::Num(u8(1));
    let r1 = loan_write(a) { |w| upd(w, true) }; let v1 = loan_read(a) { |r| num(r) };
    assert(r1 == u8(1)); assert(v1 == u8(5));
    let r2 = loan_write(a) { |w| upd(w, false) }; let v2 = loan_read(a) { |r| num(r) };
    assert(r2 == u8(2)); assert(v2 == u8(6)); unit
}
