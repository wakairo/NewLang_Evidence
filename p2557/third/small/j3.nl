fn code(k: usize) -> Option<usize> { if (k > usize(3)) { Option<usize>::None } else { Option<usize>::Some(k) } }
fn pick(k: usize) -> Array<u8,2> {
    if (k == usize(0)) { Array<u8,2>{u8(40), u8(91)} } else {
        if (k == usize(1)) { Array<u8,2>{u8(41), u8(92)} } else { Array<u8,2>{u8(42), u8(93)} }
    }
}
fn main() -> unit { let a = pick(usize(2)); let x = loan_read(a) { |r| read(element(array_span(r), usize(0))) }; assert(x == u8(42)); }
