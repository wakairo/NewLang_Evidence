struct Text { data: HeapArray<u8>, used: usize }
fn run(t: Text) -> usize {
    let Text { data, used } = t;
    release_heap(data);
    let n = loan_read(t) { |r| read(r@used) };
    n
}
fn main() -> unit { unit }
