unchecked extern(c) fn x_swap(a: ref<write,i32>, b: ref<write,i32>) -> unit;
unchecked extern(c) fn x_copy(d: span<write,u8>, s: span<read,u8>) -> unit;
fn bad(x: u8) -> u8 {
    let a = Array<u8,3>{x, x, x};
    loan_write(a) { |w|
        let s = array_span(w);
        x_copy(subspan(s, usize(0), usize(2)), subspan(s, usize(1), usize(2)));
    };
    x
}
fn main() -> unit {
    let r = bad(u8(1));
}
