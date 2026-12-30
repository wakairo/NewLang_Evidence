sum Ticket { None, Some(u8), }
fn main() -> unit {
    let ticket = Ticket::Some(u8(1));
    match ticket { None => { unit }, Some(let) => { unit }, }
}
