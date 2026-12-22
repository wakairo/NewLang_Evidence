sum Msg { Num(u8), Empty, }
fn f(m: ref<read,Msg>, n: usize) -> usize {
    loop (i = usize(0)) {
        if (i < n) {
            match m { Num(p) => { if (read(p) == u8(1)) { break i; } else { continue(i + usize(1)); } }, Empty => { break n; }, }
        } else { break n; }
    }
}
fn main() -> unit {
    let a = Msg::Num(u8(1)); let o = loan_read(a) { |r| f(r, usize(4)) };
    assert(o == usize(0)); unit
}
