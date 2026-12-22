fn maxv(input: ref<read,Array<u8,4>>) -> u8 {
    let view = array_span(input);
    loop (i = usize(0), m = u8(0)) {
        if (i < len(view)) { let x = read(element(view, i)); if (x > m) { continue(i + usize(1), x); } else { continue(i + usize(1), m); } } else { break m; }
    }
}
fn main() -> unit { let a = Array<u8,4>{u8(1),u8(200),u8(3),u8(150)}; let n = loan_read(a) { |r| maxv(r) }; assert(n == u8(200)); unit }
