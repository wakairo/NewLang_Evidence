// Short functions that call one another: eight levels, two calls in each.
fn digit(x: u8) -> u8 { if (x >= u8(48) && x <= u8(57)) { x - u8(48) } else { x % u8(10) } }
fn pair(x: u8, y: u8) -> u8 { let a = digit(x); let b = digit(y); if (a > b) { a } else { b } }
fn four(x: u8, y: u8) -> u8 { let a = pair(x, y); let b = pair(y, a); if (a == b) { x } else { b } }
fn eight(x: u8, y: u8) -> u8 { let a = four(x, y); let b = four(a, y); if (a < b) { b - a } else { a } }
fn row(x: u8, y: u8) -> u8 { let a = eight(x, y); let b = eight(y, a); if (b > u8(4)) { a } else { b } }
fn block(x: u8, y: u8) -> u8 { let a = row(x, y); let b = row(b_of(a), y); if (a != b) { b } else { y } }
fn b_of(x: u8) -> u8 { if (x < u8(200)) { x + u8(50) } else { x } }
fn page(x: u8, y: u8) -> u8 { let a = block(x, y); let b = block(y, a); if (a <= b) { b } else { a } }
fn book(x: u8, y: u8) -> u8 { let a = page(x, y); let b = page(a, b_of(y)); if (a == b) { u8(1) } else { b } }
export(c) fn calls_run(x: u8, y: u8) -> u8 { let a = book(x, y); let b = book(y, a); if (a > b) { a } else { b } }
