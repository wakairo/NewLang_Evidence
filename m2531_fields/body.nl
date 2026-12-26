export(c) fn state_step(nonnull s: ref<write,state>, at: u32) -> i32 {
    let have = state_x_have(s);
    if (have == u32(0)) { return i32(-1); } else { unit };
    set_state_x_have(s, have - u32(1));
    let w = Array<u8,16>{u8(0),u8(0),u8(0),u8(0),u8(0),u8(0),u8(0),u8(0),u8(0),u8(0),u8(0),u8(0),u8(0),u8(0),u8(0),u8(0)};
    loan_write(w) { |r| state_window(s, r) };
    if (at < u32(16)) { loan_read(w) { |r| i32(read(element(array_span(r), usize(at)))) } } else { i32(-2) }
}
