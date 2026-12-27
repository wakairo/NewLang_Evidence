fn f0(x: u32) -> u32 { if (x < u32(1000)) { x + u32(1) } else { u32(0) } }
fn f1(x: u32) -> u32 { let a0 = f0(x); let a1 = f0(a0); let a2 = f0(a1); a2 }
fn f2(x: u32) -> u32 { let a0 = f1(x); let a1 = f1(a0); let a2 = f1(a1); a2 }
fn f3(x: u32) -> u32 { let a0 = f2(x); let a1 = f2(a0); let a2 = f2(a1); a2 }
fn f4(x: u32) -> u32 { let a0 = f3(x); let a1 = f3(a0); let a2 = f3(a1); a2 }
fn f5(x: u32) -> u32 { let a0 = f4(x); let a1 = f4(a0); let a2 = f4(a1); a2 }
fn f6(x: u32) -> u32 { let a0 = f5(x); let a1 = f5(a0); let a2 = f5(a1); a2 }
fn f7(x: u32) -> u32 { let a0 = f6(x); let a1 = f6(a0); let a2 = f6(a1); a2 }
fn f8(x: u32) -> u32 { let a0 = f7(x); let a1 = f7(a0); let a2 = f7(a1); a2 }
export(c) fn top(x: u32) -> u32 { f8(x) }
