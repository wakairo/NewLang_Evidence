sum Action { Keep, End, }
fn main() -> unit {
    let outside = lifetime_domain();
    let t = Action::Keep;
    match t {
        Keep => { unit },
        End => { finalize_domain(outside) },
    };
    finalize_domain(outside)
}
