struct S { n: usize, t: m32 }
fn run(s: ref<write,S>, n: usize) -> unit {
    loop (i = usize(0)) {
        if (i < n) { let v = read(s@t); store(s@t, v + m32(1)); continue(i + usize(1)); } else { break unit; }
    }
}
fn main() -> unit { let v = S { n: usize(0), t: m32(0) }; loan_write(v) { |r| run(r, usize(3)) }; let x = v@t; assert(x == m32(3)); unit }
