fn exchange(left: ref<write,usize>, right: ref<write,usize>) -> unit {
    swap(left, right)
}
fn write_at(to: ref<write,usize>, value: usize) -> unit { store(to, value) }
fn observed(one: ref<write,usize>, other: ref<write,usize>) -> usize {
    write_at(other, usize(11));
    exchange(one, one);
    read(one)
}
fn main() -> unit {
    let a = usize(7);
    let b = usize(0);
    let got = loan_write(a) { |left| loan_write(b) { |right| observed(left, right) } };
    assert(got == usize(7));
    assert(b == usize(11));
    unit
}
