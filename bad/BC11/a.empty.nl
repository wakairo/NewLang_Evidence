unchecked extern(c) fn x_clear(s: span<write,u8>) -> unit;
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    x_clear(d);
    ready
}
fn main() -> unit { unit }
