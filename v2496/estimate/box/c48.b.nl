struct Easy { sock: u32, left: usize }

fn xfer_send(data: ref<write,Easy>, buffer: ref<read,Array<u8,16>>, from: usize, buflen: usize) -> usize {
    if (from >= usize(16)) { return usize(0); } else { unit };
    let first = read(element(array_span(buffer), from));
    if (first == u8(0)) { return usize(0); } else { unit };
    if (buflen > usize(2)) { usize(2) } else { buflen }
}

fn writable(sock: u32, left: usize) -> bool { sock > u32(0) }

fn send_blocking(data: ref<write,Easy>, buffer: ref<read,Array<u8,16>>, buflen: usize) -> u8 {
    if (buflen > usize(16)) { return u8(1); } else { unit };
    loop (from = usize(0)) {
        if (from < buflen) {
            let rest = buflen - from;
            let sent = xfer_send(data, buffer, from, rest);
            if (sent > rest) { return u8(1); } else { unit };
            if (sent == rest) { return u8(0); } else { unit };
            let sock = read(data@sock);
            if (sock == u32(0)) { return u8(55); } else { unit };
            let left = read(data@left);
            if (writable(sock, left)) { unit } else { return u8(55); };
            if (from > usize(16)) { return u8(1); } else { unit };
            if (sent > usize(16)) { return u8(1); } else { unit };
            continue(from + sent);
        } else { return u8(0); }
    }
}

fn main() -> unit {
    let t = Array<u8,16>{u8(97), u8(98), u8(99), u8(1), u8(1), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let e = Easy { sock: u32(3), left: usize(5) };
    let r = loan_write(e) { |d| loan_read(t) { |p| send_blocking(d, p, usize(5)) } };
    assert(r == u8(0));
    unit
}
