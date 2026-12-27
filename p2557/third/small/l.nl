fn at(s: span<read,u8>, w: usize, h: usize, x: usize, y: usize) -> u8 {
    if (w > usize(4096) || h > usize(4096)) { return u8(0); } else { unit };
    if (len(s) < { h * w }) { return u8(0); } else { unit };
    if (x >= w || y >= h) { return u8(0); } else { unit };
    read(element(s, { y * w } + x))
}
fn area(w: u32, h: u32, a: u32, b: u32) -> u32 {
    if (a > w || w > u32(60000) || b > h || h > u32(60000)) { return u32(0); } else { unit };
    a * b
}
fn dot(x: i32, y: i32, n: i32) -> i32 {
    if (n > i32(30000) || x > n || y > n || x < i32(-30000) || y < i32(-30000)) { return i32(0); } else { unit };
    x * y
}
fn main() -> unit { unit }
