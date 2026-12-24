struct Counter { v: u8 }
struct Cntr { v: u8 }
struct CounterAbcde { v: u8 }
struct LinkedRecord { v: u8, next: Option<ptr<LinkedRecord>> }
struct Hold {
    n: u8,
    fld: LifetimeDomain,
}
fn main() -> unit { unit }
