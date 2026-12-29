sum Permit { Absent, Ready(LifetimeDomain), }

fn finish_permit(t: Permit) -> unit {
    match t {
        Absent => { return unit; },
        Ready(scope) => { return unit; },
    }
}

fn main() -> unit { finish_permit(Permit::Absent) }
