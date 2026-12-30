struct Neighbor { next: u8, tag: u8 }
fn relink(left: ref<write,Neighbor>, right: ref<write,Neighbor>) -> unit {
    let value = u8(1); store(left@next, value);
    store(right@next, u8(2))
}
fn main() -> unit {
    let left = Neighbor { next: u8(0), tag: u8(17) };
    let right = Neighbor { next: u8(0), tag: u8(29) };
    loan_write(left) { |l| loan_write(right) { |r| relink(l, r); } };
    assert(left@next == u8(1));
    assert(right@next == u8(2));
    assert(left@tag == u8(17));
    assert(right@tag == u8(29))
}
