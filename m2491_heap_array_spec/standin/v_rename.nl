struct Text { data: LifetimeDomain, used: usize }
fn new_text(data: LifetimeDomain) -> Text { Text { data: data, used: usize(0) } }
fn end_text(t: Text) -> unit { let Text { data: d, used: u } = t; finalize_domain(d) }
fn main() -> unit {
    let t = new_text(lifetime_domain());
    end_text(t)
}
