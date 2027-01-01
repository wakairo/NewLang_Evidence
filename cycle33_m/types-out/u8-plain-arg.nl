fn eat(a: u8) -> unit { let u = a; unit }
fn work() -> unit {
    let v0 = u8(3);
    let v1 = v0; eat(v1); unit
}
fn main() -> unit { work() }
