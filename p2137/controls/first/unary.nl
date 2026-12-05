fn echo(received: u8) -> u8 {
    let saved = received;
    saved
}

fn main() -> unit {
    let marker = u8(91);
    let answer = echo(marker);
    let held = answer;
    let unchanged = marker;
    unit
}
