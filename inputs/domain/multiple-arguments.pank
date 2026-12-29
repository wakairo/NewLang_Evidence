sum Permit { Absent, Ready(LifetimeDomain), }

fn finish_permit(t: Permit, marker: bool) -> unit {
    match t {
        Absent => { return unit; },
        Ready(scope) => { finalize_domain(scope); return unit; },
    }
}

fn main() -> unit { finish_permit(Permit::Absent, true) }
