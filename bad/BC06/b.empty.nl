unchecked extern(c) fn x_read(s: span<write,u8>) -> usize;
unchecked extern(c) fn x_put(s: span<read,u8>) -> unit;
fn take_in(s: span<write,u8>) -> usize { x_read(s) }
fn bad(s: span<write,u8>) -> unit {
    let n = take_in(s);
    let t = subspan(s, usize(0), n);
    x_put(t);
}
fn main() -> unit { unit }
