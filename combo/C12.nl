fn div(a: usize, b: usize, calls: ref<write,usize>) -> bool {
    let c = read(calls);
    if (c < usize(100)) { store(calls, c + usize(1)) } else { unit };
    if (b == usize(0)) { false } else {
        let q = a / b;
        q >= usize(2)
    }
}
fn signal(a: usize, b: usize, calls: ref<write,usize>) -> bool {
    let both = a > usize(1) && div(a, b, calls);
    let any = both || div(b, a, calls) || a == b;
    any
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    let calls = usize(0);
    let r = loan_write(calls) { |c| signal(len(s), usize(x), c) };
    if (calls <= usize(10)) {
        let tens = calls * usize(10);
        if (r) { tens + usize(1) } else { tens }
    } else { usize(999) }
}
