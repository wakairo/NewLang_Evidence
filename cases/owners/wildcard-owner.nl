sum Parcel { Ready(HeapArray<u8>), Empty, }
fn allocate() -> Parcel {
    match try_heap_array<u8>(usize(2)) {
        None => { Parcel::Empty },
        Some(data) => { Parcel::Ready(data) },
    }
}
fn forward() -> Parcel { allocate() }
fn main() -> unit {
    match forward() { Ready(_) => { unit }, Empty => { unit }, }
}
