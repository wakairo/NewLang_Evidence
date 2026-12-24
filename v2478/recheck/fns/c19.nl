struct Progress { speeder_c: u32, keep_speed_ms: u32 }
struct Easy { progress: Progress, other: u32 }
fn pgrs_speedinit(data: ref<write,Easy>) -> unit { store(data@progress@keep_speed_ms, u32(0)) }
fn pgrs_send_pause(data: ref<write,Easy>, enable: bool) -> unit {
    if (enable) { unit } else {
        store(data@progress@speeder_c, u32(0));
        pgrs_speedinit(data)
    }
}
fn main() -> unit {
    let e = Easy { progress: Progress { speeder_c: u32(3), keep_speed_ms: u32(4) }, other: u32(9) };
    loan_write(e) { |d| pgrs_send_pause(d, true) };
    let kept = e@progress@speeder_c;
    assert(kept == u32(3));
    loan_write(e) { |d| pgrs_send_pause(d, false) };
    let a = e@progress@speeder_c;
    let b = e@progress@keep_speed_ms;
    let c = e@other;
    assert(a == u32(0));
    assert(b == u32(0));
    assert(c == u32(9));
    unit
}
