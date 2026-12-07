from pathlib import Path


here = Path(__file__).resolve().parent
project = """struct Route { marker: u8, lane: u8 }

fn choose(input: Route) -> u8 {
    let copied = input@lane;
    copied
}

fn main() -> unit {
    let original = Route{lane: u8(147), marker: u8(26)};
    let selected = choose(original);
    let lane_after = original@lane;
    let marker_after = original@marker;
    let saved = selected;
    return unit;
}
"""
receive = """struct Settings { speed: u8, checksum: u8 }

fn inspect(tag: u8, state: Settings) -> u8 {
    let Settings{checksum, speed} = state;
    let still_live = state@speed;
    return checksum;
}

fn main() -> unit {
    let knobs = Settings{checksum: u8(219), speed: u8(83)};
    let revision = u8(5);
    let answer = inspect(revision, knobs);
    let checksum = knobs@checksum;
    let original_speed = knobs@speed;
    let retained_answer = answer;
    unit
}
"""
siblings = """struct Limits { retry: u8, slots: u8 }

fn report(low: Limits, high: Limits) -> u8 {
    let low_slots = low@slots;
    let high_retry = high@retry;
    return high_retry;
}

fn main() -> unit {
    let first = Limits{slots: u8(17), retry: u8(151)};
    let second = Limits{retry: u8(204), slots: u8(49)};
    let forward = report(first, second);
    let reversed = report(second, first);
    let first_retry = first@retry;
    let second_slots = second@slots;
    let copy_forward = forward;
    let copy_reversed = reversed;
    unit
}
"""
control = project.replace("input: Route", "input: u8").replace("input@lane", "input")
control = control.replace("    let selected = choose(original);", "    let lane = original@lane;\n    let selected = choose(lane);")
sources = {
    "project": project,
    "receive": receive,
    "positional": siblings,
    "constructor": project.replace("choose(original)", "choose(Route{marker: u8(209), lane: u8(51)})"),
    "scalar-control": control,
    "bad-scalar-actual": project.replace("choose(original)", "choose(u8(147))"),
    "bad-field": project.replace("input@lane", "input@missing"),
}
for name, source in sources.items():
    (here / f"{name}.nl").write_text(source)
