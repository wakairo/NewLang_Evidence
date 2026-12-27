fn share(total: u32, n: u32, used: u32) -> u32 {
    if (n <= used) { return u32(0); } else { unit };
    total / { n - used }
}
fn sshare(total: i32, n: i32, used: i32) -> i32 {
    if (n <= used || used < i32(0)) { return i32(0); } else { unit };
    total / { n - used }
}
fn rat(total: u32, n: u32, m: u32) -> u32 {
    if (n == u32(0) || m < n) { return u32(0); } else { unit };
    total % m
}
fn main() -> unit { unit }
