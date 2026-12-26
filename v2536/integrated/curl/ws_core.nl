// curl 8.24.0 lib/ws.c ws_send_raw_blocking（c48）。元は v2526/reshape/c48.nl。変えたのは、Cの側の綴りと、CURLcode を u32 にしたこと
extern(c, struct Curl_easy) type Curl_easy;
unchecked extern(c, Curl_xfer_send) fn xfer_send(d: ref<write,Curl_easy>, buf: span<read,u8>, eos: bool, sent: ref<write,usize>) -> u32;
unchecked extern(c, Curl_timeleft_ms) fn time_left(d: ref<write,Curl_easy>) -> i64;
unchecked extern(c) fn conn_sock(d: ref<read,Curl_easy>) -> i32;
unchecked extern(c) fn wait_writable(sock: i32, ms: i64) -> i32;
unchecked extern(c) fn fail_timeout(d: ref<write,Curl_easy>) -> unit;
unchecked extern(c) fn fail_wait(d: ref<write,Curl_easy>) -> unit;

export(c) fn send_blocking(nonnull d: ref<write,Curl_easy>, nonnull buffer: span<read,u8>) -> u32 {
    let n = len(buffer);
    loop (at = usize(0)) {
        if (at < n) {
            let left = n - at;
            let sent = usize(0);
            let r = loan_write(sent) { |w| xfer_send(d, subspan(buffer, at, left), false, w) };
            if (r != u32(0)) { return r; } else { unit };
            assert(sent <= left);
            let now = at + sent;
            if (now < n) {
                let sock = conn_sock(d);
                let ms = time_left(d);
                if (ms < i64(0)) { fail_timeout(d); return u32(55); } else { unit };
                if (sock == i32(-1)) { return u32(55); } else { unit };
                let ev = wait_writable(sock, if (ms == i64(0)) { i64(500) } else { ms });
                if (ev < i32(0)) { fail_wait(d); return u32(55); } else { unit };
                continue(now);
            } else { return u32(0); }
        } else { return u32(0); }
    }
}
