struct Ct { freq: u16, len: u16 }
fn main() -> unit { unit }
fn bump(bl: ref<write,Array<u16,39>>, at: usize) -> unit {
    let b = array_span(bl);
    assert(at < usize(39));
    
    store(element(b, at), u16(1))
}
fn t(bl: ref<write,Array<u16,39>>, c: bool) -> unit { if (c) { unit } else { bump(bl, usize(1)) }; bump(bl, usize(2)) }
