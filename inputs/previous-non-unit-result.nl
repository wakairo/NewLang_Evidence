sum Permit { Absent, Ready(LifetimeDomain), }

fn finish_permit(t: Permit) -> u8 {
    match t {
        Absent => { return u8(1); },
        Ready(scope) => { finalize_domain(scope); return u8(1); },
    }
}

fn main() -> unit { assert(finish_permit(Permit::Absent) == u8(1)); }
