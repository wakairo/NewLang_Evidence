sum Sig { Idle, Val(u8), Big(u8) }
fn go(r: ref<read,Sig>, d: ref<read,Array<u8,2>>) -> u8 { match r { Idle => { unit }, Val(_) => { return u8(2); }, Big(_) => { return u8(3); } }; let i = match r { Idle => { usize(0) }, Val(_) => { usize(9) }, Big(_) => { usize(9) } }; read(element(array_span(d), i)) }
fn main() -> unit { unit }
