struct Attr { stacksize: usize, guardsize: usize, stackaddr: usize }

fn set_stacksize(a: ref<write,Attr>, size: usize) -> i32 {
    if (size < usize(2048)) {
        i32(22)
    } else {
        let over = size - usize(2048);
        if (over > usize(4611686018427387903)) {
            i32(22)
        } else {
            let old_addr = replace(a@stackaddr, usize(0));
            let old_size = replace(a@stacksize, size);
            i32(0)
        }
    }
}

fn expect(size: usize, code: i32, want_size: usize, want_addr: usize) -> unit {
    let attr = Attr { stacksize: usize(131072), guardsize: usize(8192), stackaddr: usize(7) };
    let got = loan_write(attr) { |w| set_stacksize(w, size) };
    assert(got == code);
    assert(attr@stacksize == want_size);
    assert(attr@stackaddr == want_addr);
    assert(attr@guardsize == usize(8192));
    unit
}

fn main() -> unit {
    expect(usize(0), i32(22), usize(131072), usize(7));
    expect(usize(2047), i32(22), usize(131072), usize(7));
    expect(usize(2048), i32(0), usize(2048), usize(0));
    expect(usize(4611686018427389951), i32(0), usize(4611686018427389951), usize(0));
    expect(usize(4611686018427389952), i32(22), usize(131072), usize(7));
    unit
}
