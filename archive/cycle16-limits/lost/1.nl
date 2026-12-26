fn f(x: u8, y: u8) -> u8 { assert(x == u8(3)); assert(y == u8(3)); let v1 = if (x != u8(3)) { if (x <= u8(8)) { y } else { if (y <= x) { x - y } else { u8(0) } } } else { x / u8(16) }; let v2 = y / u8(2); if (v1 == u8(3)) { let z3 = u8(1) - x; unit } else { unit }; if (y < v1) { let z4 = x + v2; unit } else { unit }; u8(0) }
fn main() -> unit { unit }
