sum Ticket { Vacant, Held(LifetimeDomain), Failed(u8), }
fn main() -> unit { let life = lifetime_domain(); let t = Ticket::Held(life);
 match t { Vacant => { unit }, Held(a) => { finalize_domain(a) }, Failed(c) => { unit }, } }
