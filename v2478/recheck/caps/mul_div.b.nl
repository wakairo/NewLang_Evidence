fn size(n: usize) -> usize {
    if (n < usize(1000000)) { let a = n * usize(4); let b = a / usize(3); b + usize(4) } else { usize(0) }
}
fn main() -> unit { let x = size(usize(6)); assert(x == usize(12)); unit }
