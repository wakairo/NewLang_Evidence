struct Text { data: LifetimeDomain, used: usize }
fn new_text(data: LifetimeDomain) -> Text { Text { data: data, used: usize(0) } }
fn end_text(t: Text) -> unit { let Text { data, used } = t; finalize_domain(data) }
fn main() -> unit {
    let t = new_text(lifetime_domain());
    end_text(t)
}
fn put(t: ref<write,Text>) -> unit { store(t@used, usize(1)) }
