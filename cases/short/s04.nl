fn bump(r: ref<write,u32>, by: u32) -> unit {
    let v = read(r);
    if (v < u32(1000000)) { if (by < u32(1000)) { store(r, v + by) } else { unit } } else { unit }
}
fn pair(r: ref<write,u32>) -> unit { bump(r, u32(1)); bump(r, u32(2)) }
fn quad(r: ref<write,u32>) -> unit { pair(r); pair(r) }
fn oct(r: ref<write,u32>) -> unit { quad(r); quad(r) }
fn many(r: ref<write,u32>, n: usize) -> unit {
    loop (i = usize(0)) {
        if (i < n) { oct(r); continue(i + usize(1)); } else { break unit; }
    }
}
fn total(n: usize) -> u32 {
    let x = u32(5);
    loan_write(x) { |w| many(w, n); many(w, n) };
    x
}
fn main() -> unit {
    let a = total(usize(0));
    assert(a == u32(5));
    let b = total(usize(10));
    assert(b == u32(245));
}
