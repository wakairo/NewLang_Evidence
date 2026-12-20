fn stage_contrast(input: u8) -> bool { input == u8(41) }
fn main() -> unit {
    let observed = stage_contrast(u8(41));
    assert(observed);
}
