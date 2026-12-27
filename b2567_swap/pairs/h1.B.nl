fn touch(s: span<write,u32>) -> unit { if (len(s) > usize(3)) { store(element(s, usize(3)), u32(0)); } else { unit } }
fn main() -> unit {
    let a = Array<u32,4>{u32(3), u32(3), u32(3), u32(3)};
    loan_write(a) { |r|
        let s = array_span(r);
        if (read(element(s, usize(1))) == u32(0)) { unit } else { touch(s); let q = u32(100) / read(element(s, usize(1))); unit }
    };
    unit
}
