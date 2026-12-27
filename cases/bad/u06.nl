struct Text { data: HeapArray<u8>, used: usize }
fn run(t: Text) -> usize {
    let Text { data, used } = t;
    release_heap(data);
    let n = loan_read(t) { |r| read(r@used) };
    n
}
fn main() -> unit {
    match try_heap_array<u8>(usize(2)) {
        None => { unit },
        Some(b) => { let n = run(Text { data: b, used: usize(1) }); assert(n == usize(1)); },
    }
}
