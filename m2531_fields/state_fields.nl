// Made by fields.py; edit the list instead.
extern(c) type state;
unchecked extern(c) fn state_fd(s: ref<read,state>) -> i32;
unchecked extern(c) fn state_x_have(s: ref<read,state>) -> u32;
unchecked extern(c) fn set_state_x_have(s: ref<write,state>, v: u32) -> unit;
unchecked extern(c) fn state_window(s: ref<read,state>, to: ref<write,Array<u8,16>>) -> unit;
unchecked extern(c) fn state_bb(s: ref<read,state>) -> bool;
unchecked extern(c) fn set_state_bb(s: ref<write,state>, v: bool) -> unit;
