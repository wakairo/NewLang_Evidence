struct A { value: u8 }
struct B { value: u8 }
fn accept(item: A) -> A { item }
fn main() -> unit {
    let actual = B { value: u8(19) };
    let wrong = accept(actual);
    unit
}
