struct Pt { x: u8, y: u8 }
sum Msg { At(Pt), Empty, }
fn setpt(p: ref<write,Pt>) -> unit { let o = replace(p, Pt { x: u8(4), y: u8(5) }); unit }
fn upd(m: ref<write,Msg>) -> unit {
    match m { At(p) => { setpt(p) }, Empty => { unit }, }
}
fn getx(m: ref<read,Msg>) -> u8 { match m { At(p) => { let v = read(p); v@x }, Empty => { u8(0) }, } }
fn main() -> unit {
    let a = Msg::At(Pt { x: u8(1), y: u8(2) });
    let u = loan_write(a) { |w| upd(w) };
    let x = loan_read(a) { |r| getx(r) };
    assert(x == u8(4)); unit
}
