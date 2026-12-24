struct Utmpx { kind: i32 }
fn getutxent() -> Option<ptr<Utmpx>> {
    Option<ptr<Utmpx>>::None
}
fn main() -> unit {
    match getutxent() { None => { unit }, Some(p) => { assert(false); unit }, }
}
