fn retain_signal(input: bool) -> bool {
    let retained = input;
    retained
}

fn relay_signal(input: bool) -> bool {
    leaf_relay(input)
}

fn main() -> unit {
    let within = usize(4) < usize(13);
    let outside = usize(19) < usize(6);
    let accepted = relay_signal(within);
    let rejected = relay_signal(outside);
    let accepted_copy = accepted;
    let rejected_copy = rejected;
    let original = within;
    unit
}

fn leaf_relay(input: bool) -> bool { retain_signal(input) }
