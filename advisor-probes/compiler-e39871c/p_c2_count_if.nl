fn count(input: ref<read,Array<u8,4>>) -> usize {
    let view = array_span(input);
    loop (i = usize(0), c = usize(0)) {
        if (i < len(view)) { if (read(element(view, i)) > u8(100)) { if (c < len(view)) { continue(i + usize(1), c + usize(1)); } else { break c; } } else { continue(i + usize(1), c); } } else { break c; }
    }
}
fn main() -> unit { let a = Array<u8,4>{u8(1),u8(200),u8(3),u8(150)}; let n = loan_read(a) { |r| count(r) }; assert(n == usize(2)); unit }
