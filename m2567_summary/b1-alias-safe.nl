struct W { size: usize, pos: usize }
fn f(p: ref<write,W>, q: ref<write,W>, n: usize) -> usize {
    if (read(p@size) == usize(0)) { usize(0) } else { store(q@size, n); usize(100) / read(p@size) }
}
export(c) fn top(n: usize) -> usize {
    let a = W { size: usize(3), pos: usize(0) };
    let b = W { size: usize(3), pos: usize(0) };
    loan_write(a) { |x| loan_write(b) { |y| f(x, y, n) } }
}
