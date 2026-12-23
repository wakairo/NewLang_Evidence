sum Ticket { Vacant, Held(LifetimeDomain), }

fn pass_ticket(ticket: Ticket) -> Ticket { ticket }

fn main() -> unit {
    let ticket = pass_ticket(Ticket::Vacant);
    match ticket {
        Vacant => { unit },
        Held(original) => { finalize_domain(original) },
    }
}
