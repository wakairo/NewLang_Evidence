fn f(a: ref<write,u8>, b: ref<write,u8>) -> u8 {
    store(a, u8(1)); store(b, u8(9)); let k = read(a);
    if (k == u8(9)) { assert(false); u8(99) } else { u8(1) }
}
fn main() -> unit { let x = u8(1); let r = loan_write(x) { |p| f(p, p) }; assert(r < u8(200)) }
