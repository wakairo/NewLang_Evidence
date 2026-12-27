struct Clock { data: HeapArray<u32>, period: u32, ticks: u32 }
fn advance(ticks: ref<write,u32>) -> u32 {
    let old = replace(ticks, u32(12345));
    old
}
fn phase(c: ref<write,Clock>) -> u32 {
    if (read(c@period) == u32(0)) { u32(0) } else {
        let old = advance(c@ticks);
        read(c@ticks) % read(c@period)
    }
}
fn run(p: u32) -> u32 {
    let b = match try_heap_array<u32>(usize(2)) { Some(v) => { v }, None => { return u32(77); } };
    let c = Clock { data: b, period: p, ticks: u32(1) };
    let r = loan_write(c) { |w| phase(w) };
    let Clock { data, period, ticks } = c;
    release_heap(data);
    r
}
fn main() -> unit {
    let a = run(u32(100));
    assert(a == u32(45));
    let b = run(u32(0));
    assert(b == u32(0));
}
