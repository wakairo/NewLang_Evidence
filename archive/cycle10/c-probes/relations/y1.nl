fn f(s: ref<read,Array<u8,8>>, off: usize, i: usize, c: bool) -> u8 {
  let t = array_span(s);
  if (off > usize(8)) { return u8(0); } else { unit };
  let room = if (c) { usize(8) - off } else { usize(0) };
  if (i < room) { read(element(t, off + i)) } else { u8(0) }
}
fn main() -> unit { unit }
