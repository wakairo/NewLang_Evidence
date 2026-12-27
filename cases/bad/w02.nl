fn mean(total: u32, count: u32) -> u32 {
    total / count
}
fn run(n: u32) -> u32 {
    let good = mean(u32(90), u32(9));
    let poor = mean(good, n);
    poor
}
fn main() -> unit {
    let v = run(u32(0));
}
