// a user writes the place directly | A
// Cursor A: the struct holds the length and the place; the input goes beside it.
// size lets the functions notice an input of another length, and only that.
struct Cursor { size: usize, at: usize }
fn cursor(b: span<read,u8>) -> Cursor { Cursor { size: len(b), at: usize(0) } }
fn peek(b: span<read,u8>, c: ref<read,Cursor>) -> Option<u8> {
    let at = read(c@at);
    if (at < len(b)) { Option<u8>::Some(read(element(b, at))) } else { Option<u8>::None }
}
fn step(b: span<read,u8>, c: ref<write,Cursor>) -> unit { let at = read(c@at); if (at < len(b)) { store(c@at, at + usize(1)) } else { unit } }
fn go(c: ref<write,Cursor>) -> unit { store(c@at, usize(999)) }
fn main() -> unit { unit }
