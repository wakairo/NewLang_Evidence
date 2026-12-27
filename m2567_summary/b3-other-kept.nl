fn set(p: ref<write,usize>, n: usize) -> unit { store(p, n); unit }
export(c) fn top(n: usize) -> usize {
    let a = usize(3); let b = usize(4);
    loan_write(a) { |x| loan_write(b) { |y| if (read(x) == usize(0)) { usize(0) } else { set(y, n); usize(100) / read(x) } } }
}
