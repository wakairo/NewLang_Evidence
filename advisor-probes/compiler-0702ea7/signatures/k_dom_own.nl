struct Node { v: u16, next: Option<ptr<Node>> }
fn f(d: LifetimeDomain) -> unit { finalize_domain(d); unit }
fn main() -> unit { let d = lifetime_domain(); f(d); unit }
