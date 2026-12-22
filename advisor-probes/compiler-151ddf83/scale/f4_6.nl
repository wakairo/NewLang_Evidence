fn g0(x: u8) -> u8 { x }
fn g1(x: u8) -> u8 { let a0 = g0(x); let a1 = g0(a0); let a2 = g0(a1); let a3 = g0(a2); a3 }
fn g2(x: u8) -> u8 { let a0 = g1(x); let a1 = g1(a0); let a2 = g1(a1); let a3 = g1(a2); a3 }
fn g3(x: u8) -> u8 { let a0 = g2(x); let a1 = g2(a0); let a2 = g2(a1); let a3 = g2(a2); a3 }
fn g4(x: u8) -> u8 { let a0 = g3(x); let a1 = g3(a0); let a2 = g3(a1); let a3 = g3(a2); a3 }
fn g5(x: u8) -> u8 { let a0 = g4(x); let a1 = g4(a0); let a2 = g4(a1); let a3 = g4(a2); a3 }
fn g6(x: u8) -> u8 { let a0 = g5(x); let a1 = g5(a0); let a2 = g5(a1); let a3 = g5(a2); a3 }
fn main() -> unit { unit }
