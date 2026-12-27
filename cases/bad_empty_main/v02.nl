struct Ratio { data: HeapArray<u8>, div: u32 }
fn reset(d: ref<write,u32>) -> unit { store(d, u32(0)) }
fn divide(t: ref<write,Ratio>) -> u32 {
    if (read(t@div) != u32(0)) {
        reset(t@div);
        u32(100) / read(t@div)
    } else { u32(0) }
}
fn main() -> unit { unit }
