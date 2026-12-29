sum Parcel { Ready(HeapArray<u8>), Empty, }
fn empty() -> Parcel { Parcel::Empty }
fn forward() -> Parcel { empty() }
fn main() -> unit { let received = forward(); unit }
