sum Msg { Num(u8), Empty, }
fn inner(p: ref<write,u8>, v: u8) -> u8 { replace(p, v) }
fn mid(p: ref<write,u8>, v: u8) -> u8 { inner(p, v) }
fn upd(m: ref<write,Msg>) -> u8 { match m { Num(p) => { mid(p, u8(7)) }, Empty => { return u8(0); }, } }
fn main() -> unit {
    let a = Msg::Num(u8(1));
    let o = loan_write(a) { |w| upd(w) };
    assert(o == u8(1));
    match a { Num(v) => { assert(v == u8(7)); }, Empty => { assert(false); }, };
    unit
}
