struct Ring { head: usize, count: usize }
fn adv(r: Ring) -> Ring { let h = (r@head % usize(8)) + usize(1); Ring { head: if (h < usize(8)) { h } else { usize(0) }, count: r@count } }
fn main() -> unit { let r = adv(Ring { head: usize(7), count: usize(1) }); assert(r@head == usize(0)); unit }
