struct extern { a: u8 }
struct export { a: u8 }
fn main() -> unit { let h = extern { a: u8(1) }; let x = h@a; unit }
