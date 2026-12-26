extern(c) type gz_state;
unchecked extern(c) fn gz_avail_in(s: ref<read,gz_state>) -> u32;
unchecked extern(c) fn gz_set_avail_in(s: ref<write,gz_state>, v: u32) -> unit;
unchecked extern(c) fn gz_avail_out(s: ref<read,gz_state>) -> u32;
unchecked extern(c) fn gz_err(s: ref<read,gz_state>) -> i32;
unchecked extern(c) fn gz_again(s: ref<read,gz_state>) -> i32;
unchecked extern(c) fn gz_junk(s: ref<read,gz_state>) -> i32;
unchecked extern(c) fn gz_set_junk(s: ref<write,gz_state>, v: i32) -> unit;
unchecked extern(c) fn gz_set_eof(s: ref<write,gz_state>, v: i32) -> unit;
unchecked extern(c) fn gz_set_how(s: ref<write,gz_state>, v: i32) -> unit;
// 手で書く薄いC: 次の入力、inflate、エラー文（番号で選ぶ）、出力の番地と個数
unchecked extern(c) fn gz_more(s: ref<write,gz_state>) -> i32;
unchecked extern(c) fn gz_inflate(s: ref<write,gz_state>) -> i32;
unchecked extern(c) fn gz_say(s: ref<write,gz_state>, what: i32) -> unit;
unchecked extern(c) fn gz_set_have(s: ref<write,gz_state>, n: u32) -> unit;

// true なら、もう1回。ret は元のCの ret
fn step(s: ref<write,gz_state>, had: u32, ret: ref<write,i32>) -> bool {
    if (gz_avail_in(s) == u32(0)) {
        if (gz_more(s) == i32(-1)) { store(ret, gz_err(s)); return false; } else { unit };
        if (gz_avail_in(s) == u32(0)) {
            if (gz_again(s) == i32(0)) { gz_say(s, i32(-5)) } else { unit };
            return false;
        } else { unit }
    } else { unit };
    let r = gz_inflate(s);
    store(ret, r);
    if (gz_avail_out(s) < had) { gz_set_junk(s, i32(0)) } else { unit };
    if (r == i32(-2) || r == i32(2)) { gz_say(s, i32(-2)); return false; } else { unit };
    if (r == i32(-4)) { gz_say(s, i32(-4)); return false; } else { unit };
    if (r == i32(-3)) {
        if (gz_junk(s) == i32(1)) {
            gz_set_avail_in(s, u32(0)); gz_set_eof(s, i32(1)); gz_set_how(s, i32(0)); store(ret, i32(0))
        } else { gz_say(s, i32(-3)) };
        return false;
    } else { unit };
    if (gz_avail_out(s) == u32(0)) { false } else { r != i32(1) }
}
export(c) fn gz_decomp(nonnull s: ref<write,gz_state>) -> i32 {
    let had = gz_avail_out(s);
    let last = i32(0);
    loan_write(last) { |ret| loop (n = u8(0)) { if (step(s, had, ret)) { continue(n); } else { break unit; } } };
    let now = gz_avail_out(s);
    if (now <= had) { gz_set_have(s, had - now) } else { gz_set_have(s, u32(0)) };
    if (last == i32(1)) { gz_set_junk(s, i32(0)); gz_set_how(s, i32(0)); return i32(0); } else { unit };
    if (last != i32(0)) { i32(-1) } else { i32(0) }
}
