struct Header { version: u8, kind: u8, size: usize }
sum HeaderError { TooShort, BadVersion(u8), BadLength(usize), BadChecksum, }

fn checksum(bytes: span<read,u8>) -> u32 {
    loop (i = usize(0), sum = u32(0)) {
        if (i < len(bytes)) {
            continue(i + usize(1), { sum % u32(65521) } * u32(31) + u32(read(element(bytes, i))));
        } else { break sum % u32(256); }
    }
}

fn parse(packet: span<read,u8>) -> Result<Header,HeaderError> {
    let n = len(packet);
    if (n < usize(5)) { return Result<Header,HeaderError>::Err(HeaderError::TooShort); } else { };
    let version = read(element(packet, usize(0)));
    if (version != u8(2)) { return Result<Header,HeaderError>::Err(HeaderError::BadVersion(version)); } else { };
    let high = usize(read(element(packet, usize(2))));
    let low = usize(read(element(packet, usize(3))));
    let size = high * usize(256) + low;
    if (size != n - usize(5)) { return Result<Header,HeaderError>::Err(HeaderError::BadLength(size)); } else { };
    let last = n - usize(1);
    let expected = u32(read(element(packet, last)));
    if (checksum(subspan(packet, usize(0), last)) == expected) {
        Result<Header,HeaderError>::Ok(Header { version: version, kind: read(element(packet, usize(1))), size: size })
    } else {
        Result<Header,HeaderError>::Err(HeaderError::BadChecksum)
    }
}

fn code(result: Result<Header,HeaderError>) -> usize {
    match result {
        Ok(h) => { h@size },
        Err(e) => {
            match e {
                TooShort => { usize(1001) },
                BadVersion(v) => { usize(2000) + usize(v) },
                BadLength(size) => { if (size < usize(65536)) { usize(100000) + size } else { usize(3000) } },
                BadChecksum => { usize(4000) },
            }
        },
    }
}

fn main() -> unit {
    let packet = Array<u8,8>{u8(2), u8(7), u8(0), u8(3), u8(10), u8(20), u8(30), u8(0)};
    let unsealed = loan_read(packet) { |r| code(parse(array_span(r))) };
    assert(unsealed == usize(4000));
    let sealed = loan_write(packet) { |w|
        let bytes = array_span(w);
        let sum = checksum(subspan(bytes, usize(0), usize(7)));
        if (sum < u32(256)) { store(element(bytes, usize(7)), u8(sum)); true } else { false }
    };
    assert(sealed);
    let good = loan_read(packet) { |r| code(parse(array_span(r))) };
    assert(good == usize(3));
    let cut = loan_read(packet) { |r| code(parse(subspan(array_span(r), usize(0), usize(7)))) };
    assert(cut == usize(100003));
    let short = loan_read(packet) { |r| code(parse(subspan(array_span(r), usize(0), usize(4)))) };
    assert(short == usize(1001));
    loan_write(packet) { |w| store(element(array_span(w), usize(0)), u8(9)) };
    let version = loan_read(packet) { |r| code(parse(array_span(r))) };
    assert(version == usize(2009));
}
