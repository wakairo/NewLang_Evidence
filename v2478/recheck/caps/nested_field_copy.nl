struct Inner { a: u32, b: u32 }
struct Outer { inner: Inner, c: u32 }
fn clear(d: ref<write,Outer>) -> unit { let v = read(d@inner); store(d@inner, Inner { a: u32(0), b: v@b }) }
fn main() -> unit {
    let e = Outer { inner: Inner { a: u32(3), b: u32(4) }, c: u32(9) };
    loan_write(e) { |d| clear(d) };
    unit
}
