sum Ticket { Vacant, Held(LifetimeDomain), }
fn make(b: bool) -> Ticket { if (b) { Ticket::Held(lifetime_domain()) } else { Ticket::Vacant } }
fn main() -> unit { match make(true) { Vacant => { unit }, Held(a) => { finalize_domain(a) }, } }
