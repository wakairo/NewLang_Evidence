struct Ring { head: usize, count: usize }
fn adv(r: Ring) -> Ring { let m = r@head % usize(8); let h = m + usize(1); let k = if (h < usize(8)) { h } else { usize(0) }; Ring { head: k, count: r@count } }
fn main() -> unit { let r = adv(Ring { head: usize(7), count: usize(1) }); assert(r@head == usize(0)); unit }
