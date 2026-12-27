// Functions that call the one before three times, 7 levels.
fn f0(x: usize) -> usize { if (x > usize(1000)) { usize(1000) } else { x } }
fn f1(x: usize) -> usize { let a = f0(x); let b = f0(a); let c = f0(b); if (a < c) { b } else { c } }
fn f2(x: usize) -> usize { let a = f1(x); let b = f1(a); let c = f1(b); if (a < c) { b } else { c } }
fn f3(x: usize) -> usize { let a = f2(x); let b = f2(a); let c = f2(b); if (a < c) { b } else { c } }
fn f4(x: usize) -> usize { let a = f3(x); let b = f3(a); let c = f3(b); if (a < c) { b } else { c } }
fn f5(x: usize) -> usize { let a = f4(x); let b = f4(a); let c = f4(b); if (a < c) { b } else { c } }
fn f6(x: usize) -> usize { let a = f5(x); let b = f5(a); let c = f5(b); if (a < c) { b } else { c } }
fn f7(x: usize) -> usize { let a = f6(x); let b = f6(a); let c = f6(b); if (a < c) { b } else { c } }
export(c) fn run(x: usize) -> usize { f7(x) }
