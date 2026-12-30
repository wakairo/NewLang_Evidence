sum Ticket { Vacant, Held(LifetimeDomain), }
fn end(t: Ticket, n: u8) -> u8 { match t { Vacant => { n }, Held(a) => { finalize_domain(a); n }, } }
fn main() -> unit { let r = end(Ticket::Held(lifetime_domain()), u8(3)); assert(r == u8(3)) }
