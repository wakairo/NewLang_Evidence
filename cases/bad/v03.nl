struct Meter { data: HeapArray<u8>, level: u8, limit: u8 }
fn set_level(m: ref<write,Meter>, v: u8) -> unit { store(m@level, v) }
fn raise(m: ref<write,Meter>) -> u8 {
    if (read(m@level) < u8(10)) {
        set_level(m, u8(255));
        read(m@level) + u8(1)
    } else { u8(0) }
}
fn main() -> unit {
    match try_heap_array<u8>(usize(1)) {
        None => { unit },
        Some(b) => {
            let t = Meter { data: b, level: u8(5), limit: u8(9) };
            let q = loan_write(t) { |w| raise(w) };
            let Meter { data, level, limit } = t;
            release_heap(data)
        },
    }
}
