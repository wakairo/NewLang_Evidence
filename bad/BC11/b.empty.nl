unchecked extern(c) fn x_clear(s: span<write,u8>) -> unit;
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    loan_write(d) { |w| x_clear(w) };
    release_heap(d);
    ready
}
fn main() -> unit { unit }
