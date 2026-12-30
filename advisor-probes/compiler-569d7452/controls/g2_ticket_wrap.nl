sum Ticket { Vacant, Held(LifetimeDomain), }
fn wrap(d: LifetimeDomain) -> Ticket { Ticket::Held(d) }
fn main() -> unit { match wrap(lifetime_domain()) { Vacant => { unit }, Held(a) => { finalize_domain(a) }, } }
