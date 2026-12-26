sum S { Done, Back(HeapArray<u8>) }
fn f(s: S) -> unit { match s { Done => { unit }, Back(b) => { release_heap(b) }, } }
fn main() -> unit { unit }
