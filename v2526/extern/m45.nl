// 代役：tc_ioctl（薄いC。ioctl は可変長引数）。結果は、読んだ値にして、検査が値を知らないようにする
fn tc_ioctl(fd: i32, action: i32, any: ref<read,i32>) -> i32 { read(any) }
fn tcflow_(fd: i32, action: i32, any: ref<read,i32>) -> i32 { tc_ioctl(fd, action, any) }
fn main() -> unit { let a = i32(-1); let r = loan_read(a) { |x| tcflow_(i32(0), i32(1), x) }; assert(r == i32(-1)); unit }
