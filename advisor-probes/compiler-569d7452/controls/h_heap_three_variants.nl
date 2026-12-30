struct Box { data: HeapArray<u8> }
sum S { Vacant, Sealed(Box), Broken(u8), }
fn close(s: S) -> u8 { match s { Vacant => { u8(0) }, Broken(w) => { w }, Sealed(b) => { let Box { data } = b; release_heap(data); u8(1) }, } }

fn main() -> unit { let a = close(S::Broken(u8(3))); assert(a == u8(3)) }
