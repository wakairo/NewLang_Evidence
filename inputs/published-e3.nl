sum Ticket { Vacant, Spare(LifetimeDomain), Held(LifetimeDomain), }
fn main() -> unit { 
 let life = lifetime_domain();
 let t = Ticket::Held(life);
 match t { Vacant => { unit }, Spare(b) => { finalize_domain(b) }, Held(a) => { finalize_domain(a) }, } }
