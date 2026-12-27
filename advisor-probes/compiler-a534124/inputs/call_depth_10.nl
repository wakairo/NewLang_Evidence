fn f0(a: u32) -> u32 { if (a < u32(9)) { a + u32(1) } else { a } }
fn f1(a: u32) -> u32 { let b = f0(a); f0(b) }
fn f2(a: u32) -> u32 { let b = f1(a); f1(b) }
fn f3(a: u32) -> u32 { let b = f2(a); f2(b) }
fn f4(a: u32) -> u32 { let b = f3(a); f3(b) }
fn f5(a: u32) -> u32 { let b = f4(a); f4(b) }
fn f6(a: u32) -> u32 { let b = f5(a); f5(b) }
fn f7(a: u32) -> u32 { let b = f6(a); f6(b) }
fn f8(a: u32) -> u32 { let b = f7(a); f7(b) }
fn f9(a: u32) -> u32 { let b = f8(a); f8(b) }
fn f10(a: u32) -> u32 { let b = f9(a); f9(b) }
fn main() -> unit { let z = f10(u32(1)); unit }
