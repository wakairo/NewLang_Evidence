sum Ticket { Vacant, Held(LifetimeDomain), Spare(LifetimeDomain), }
fn main() -> unit { 
 let life = lifetime_domain();
 let t = Ticket::Held(life);
 match t { Vacant => { unit }, Held(a) => { finalize_domain(a) }, Spare(b) => { finalize_domain(b) }, } }
