struct Ct { freq: u16, len: u16 }
fn main() -> unit { unit }
fn bump(bl: ref<write,Array<Ct,39>>, at: usize) -> unit {
    let b = array_span(bl);
    assert(at < usize(39));
    let e = read(element(b, at)); let l = e@len;
    store(element(b, at), Ct { freq: u16(1), len: l })
}
fn t(bl: ref<write,Array<Ct,39>>, c: bool) -> unit { bump(bl, usize(1)); bump(bl, usize(2)) }
