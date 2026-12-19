sum State { true, false }
fn main() -> unit { let state = State::false; let flag = match (state) { State::true => { true }, State::false => { false } }; flag; unit }
