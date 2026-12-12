struct Preset { mode: u8, limit: usize }

fn revise(left: Preset, right: Preset) -> Preset {
    let prior = loan_write(right@limit) { |cell| let displaced = replace(cell, usize(6197)); displaced };
    let old_copy = prior;
    let baseline_mode = left@mode;
    let baseline_limit = left@limit;
    return right;
}

fn main() -> unit {
    let origin = Preset{limit: usize(4109), mode: u8(43)};
    let revised = revise(origin, origin);
    let result_mode = revised@mode;
    let result_limit = revised@limit;
    let source_mode = origin@mode;
    let source_limit = origin@limit;
    unit
}
