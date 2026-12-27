// a user writes the place directly | B
// Cursor B: a struct of C (cursor.h). Only the two functions can touch it.
extern(c, struct cursor) type Cursor;
unchecked extern(c, cursor_peek) fn c_peek(c: ref<read,Cursor>) -> i32;
unchecked extern(c, cursor_step) fn c_step(c: ref<write,Cursor>) -> unit;
fn low(x: i32) -> u8 { if (x >= i32(0) && x <= i32(255)) { u8(x) } else { u8(0) } }
// low is a function only because the compiler now stops at C with u8(x) inside Some.
fn peek(c: ref<read,Cursor>) -> Option<u8> { let x = c_peek(c); if (x >= i32(0)) { Option<u8>::Some(low(x)) } else { Option<u8>::None } }
fn step(c: ref<write,Cursor>) -> unit { c_step(c) }
fn go(c: ref<write,Cursor>) -> unit { store(c@at, usize(999)) }
fn main() -> unit { unit }
