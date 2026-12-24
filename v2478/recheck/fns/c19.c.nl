struct Progress { speeder_c: u32, keep_speed_ms: u32 }
struct Easy { progress: Progress, other: u32 }
fn pgrs_speedinit(data: ref<write,Easy>) -> unit {
    let p = read(data@progress);
    store(data@progress, Progress { speeder_c: p@speeder_c, keep_speed_ms: u32(0) })
}
fn pgrs_send_pause(data: ref<write,Easy>, enable: bool) -> unit {
    if (enable) { unit } else {
        let p = read(data@progress);
        store(data@progress, Progress { speeder_c: u32(0), keep_speed_ms: p@keep_speed_ms });
        pgrs_speedinit(data)
    }
}
fn main() -> unit {
    let e = Easy { progress: Progress { speeder_c: u32(3), keep_speed_ms: u32(4) }, other: u32(9) };
    loan_write(e) { |d| pgrs_send_pause(d, true) };
    let p = e@progress;
    let kept = p@speeder_c;
    assert(kept == u32(3));
    loan_write(e) { |d| pgrs_send_pause(d, false) };
    let q = e@progress;
    let a = q@speeder_c;
    let b = q@keep_speed_ms;
    let c = e@other;
    assert(a == u32(0));
    assert(b == u32(0));
    assert(c == u32(9));
    unit
}
