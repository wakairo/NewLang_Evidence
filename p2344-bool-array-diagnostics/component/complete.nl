struct Flags { true: bool, false: bool }
sum Flag { true, false }

fn True(False: bool) -> bool {
    if (False) { return false; } else { true }
}

fn decode(flag: Flag) -> bool {
    match flag { true => { true }, false => { false } }
}

fn main() -> unit {
    let yes = true;
    let no = false;
    true;
    false;
    let flags = Flags{true: yes, false: no};
    let copied_false = flags@false;
    let inverted_false = True(copied_false);
    let inverted_true = True(flags@true);
    let selected = if (inverted_true) { false } else { true };
    let decoded_true = decode(Flag::true);
    let decoded_false = decode(Flag::false);
    let matched_false = if (decoded_false) { false } else { true };
    assert(true);
    assert(flags@true);
    assert(inverted_false && selected);
    assert(decoded_true);
    assert(matched_false);
    unit
}

