extern fn ioctl(fd: i32, request: u64, arg: i32) -> i32;
fn tcflow(fd: i32, action: i32) -> i32 { ioctl(fd, u64(21514), action) }
fn main() -> unit { unit }
