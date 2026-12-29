fn picked(take_left: bool) -> usize {
    if (take_left) { usize(2) } else { usize(4) }
}
fn forwarded(take_left: bool) -> usize { picked(take_left) }
export(c) fn checked_value(take_left: bool) -> usize {
    let divisor = forwarded(take_left);
    usize(36) / divisor
}
