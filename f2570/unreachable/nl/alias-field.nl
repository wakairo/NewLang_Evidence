struct Q { x: u8, y: u8 }
fn f(p: ref<write,Q>, q: ref<write,Q>) -> u8 {
    let a = p@x; let b = q@x; store(a, u8(1)); store(b, u8(9)); let k = read(a);
    if (k == u8(9)) { u8(99) } else { u8(1) }
}
fn main() -> unit { let n = Q { x: u8(1), y: u8(1) }; let r = loan_write(n) { |p| f(p, p) }; assert(r < u8(200)) }
