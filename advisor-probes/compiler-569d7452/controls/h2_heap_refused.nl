sum Sent { Done(usize), Refused(HeapArray<u8>), }
fn send(d: HeapArray<u8>, ready: bool) -> Sent { if (ready) { release_heap(d); Sent::Done(usize(1)) } else { Sent::Refused(d) } }
fn wrap(d: HeapArray<u8>) -> Sent { Sent::Refused(d) }
fn close(s: Sent, n: usize) -> usize { match s { Done(k) => { k }, Refused(d) => { release_heap(d); n }, } }
