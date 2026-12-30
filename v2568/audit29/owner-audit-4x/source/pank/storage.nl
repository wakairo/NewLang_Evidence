
fn apply(primary: span<write,u8>, reverse: span<write,u8>, edit: Edit) -> bool {
    if (len(primary) != usize(32) || len(reverse) != usize(16) ||
        edit@key >= u8(16) || edit@tag >= u8(16) || edit@prior > u8(16)) {
        return false;
    } else { unit };
    let key = usize(edit@key);
    if (edit@operation == u8(2)) {
        if (edit@other >= u8(16) || edit@prior == u8(0)) {
            return false;
        } else { unit };
        store(element(primary, key), edit@tag + u8(1));
        store(element(primary, usize(edit@other)), edit@prior);
        store(element(reverse, usize(edit@tag)), edit@key + u8(1));
        store(element(reverse, usize(edit@prior - u8(1))), edit@other + u8(1));
        return true;
    } else { unit };
    if (edit@prior != u8(0)) {
        store(element(reverse, usize(edit@prior - u8(1))), u8(0));
    } else { unit };
    if (edit@operation == u8(0)) {
        store(element(primary, key), edit@tag + u8(1));
        store(element(primary, usize(16) + key), edit@value);
        store(element(reverse, usize(edit@tag)), edit@key + u8(1));
    } else {
        store(element(primary, key), u8(0));
        store(element(primary, usize(16) + key), u8(0));
    };
    true
}

fn copy_bank(destination: ref<write,Index>, source: ref<write,Index>) -> bool {
    let destination_primary = array_span(destination@primary);
    let destination_reverse = array_span(destination@reverse);
    let source_primary = array_span(source@primary);
    let source_reverse = array_span(source@reverse);
    if (len(destination_primary) != usize(32) || len(source_primary) != usize(32) ||
        len(destination_reverse) != usize(16) || len(source_reverse) != usize(16)) {
        return false;
    } else { unit };
    copy_elements(destination_primary, source_primary);
    copy_elements(destination_reverse, source_reverse);
    true
}

fn use_edit(stage: ref<write,Index>, edit: Edit) -> bool {
    apply(array_span(stage@primary), array_span(stage@reverse), edit)
}

fn apply_plan(a: ref<write,Index>, b: ref<write,Index>, plan: Plan) -> bool {
    if (plan@writes_a && !use_edit(a, plan@first)) {
        return false;
    } else { unit };
    if (plan@writes_b && !use_edit(b, plan@second)) {
        return false;
    } else { unit };
    true
}

fn run_edit(index: ref<write,Index>, edit: Edit) -> bool {
    match try_heap_array<u8>(usize(32)) {
        None => { false },
        Some(scratch_primary) => {
            match try_heap_array<u8>(usize(16)) {
                None => {
                    release_heap(scratch_primary);
                    false
                },
                Some(scratch_reverse) => {
                    let prepared = loan_write(scratch_primary) { |primary_write|
                        loan_write(scratch_reverse) { |reverse_write|
                            let primary = array_span(primary_write);
                            let reverse = array_span(reverse_write);
                            let from_primary = array_span(index@primary);
                            let from_reverse = array_span(index@reverse);
                            if (len(primary) == usize(32) && len(from_primary) == usize(32) &&
                                len(reverse) == usize(16) && len(from_reverse) == usize(16)) {
                                copy_elements(primary, from_primary);
                                copy_elements(reverse, from_reverse);
                                apply(primary, reverse, edit)
                            } else { false }
                        }
                    };
                    if (prepared) {
                        let prior_primary = replace(index@primary, scratch_primary);
                        let prior_reverse = replace(index@reverse, scratch_reverse);
                        release_heap(prior_reverse);
                        release_heap(prior_primary);
                        true
                    } else {
                        release_heap(scratch_reverse);
                        release_heap(scratch_primary);
                        false
                    }
                },
            }
        },
    }
}
