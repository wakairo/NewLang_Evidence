sum Sig { Idle, Val(u8), Big(u8) }
fn go(r: ref<read,Sig>, d: ref<read,u8>) -> ref<read,u8> { match r { Idle => { return d; }, Val(p) => { return p; }, Big(p) => { return p; }, } }
fn main() -> unit { unit }
