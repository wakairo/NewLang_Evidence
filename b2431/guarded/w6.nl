fn wire(p: usize) -> usize {
    if ({ let c = p < usize(10); c }) { let q = p + usize(1); q } else { p }
}
fn main() -> unit {
    let key = usize(1);
    let input = if ({ let c = key < usize(2); c }) { usize(5) } else { usize(6) };
    let size = wire(input);
    let queue = if ({ let c = size < usize(8); c }) { usize(7) } else { usize(9) };
    unit
}
