fn clear(r: ref<write,usize>) -> unit { store(r, usize(0)) }
fn forwarded(r: ref<write,usize>) -> unit { clear(r) }
export(c) fn retained() -> usize {
    let divisor = usize(3);
    let other = usize(7);
    loan_write(divisor) { |r| forwarded(r) };
    usize(30) / divisor
}
