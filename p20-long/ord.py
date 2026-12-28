"""Long functions as they are written by hand: a packet reader, a report and a checksum over fields.
Each block is one of several written by hand; only names and numbers differ. usage: ord.py"""
H='''fn small(c: u8) -> u8 { if (c >= u8(65) && c <= u8(90)) { c + u8(32) } else { c } }
fn put(to: span<write,u8>, at: usize, c: u8) -> usize {
    if (at < len(to)) { store(element(to, at), c); at + usize(1) } else { at }
}
fn sum(from: span<read,u8>, start: usize, end: usize) -> u32 {
    loop (i = start, total = u32(0)) {
        if (i < end && i < len(from)) {
            let c = read(element(from, i));
            let more = if (total < u32(4000000000)) { total + u32(c) } else { total };
            continue(i + usize(1), more);
        } else { break total; }
    }
}
'''
def packet(n):
    # one cursor goes through the fields; each field checks its own room
    b=[];
    def B(k):
        p,q=f'at{k}',f'at{k+1}'
        return [f'''    // field {k}: one byte
    if ({p} >= len(from)) {{ return {p}; }} else {{ unit }};
    let kind{k} = read(element(from, {p}));
    if (kind{k} == u8({k%7})) {{ return {p}; }} else {{ unit }};
    let {q} = {p} + usize(1);
''',f'''    // field {k}: two bytes, high first
    if (len(from) < usize(2) || {p} > {{ len(from) - usize(2) }}) {{ return {p}; }} else {{ unit }};
    let high{k} = read(element(from, {p}));
    let low{k} = read(element(from, {p} + usize(1)));
    let size{k} = {{ u32(high{k}) * u32(256) }} + u32(low{k});
    if (size{k} > u32({1000+k})) {{ return {p}; }} else {{ unit }};
    let {q} = {p} + usize(2);
''',f'''    // field {k}: a name up to a zero
    let {q} = loop (i = {p}) {{
        if (i < len(from)) {{
            let c = read(element(from, i));
            if (c == u8(0)) {{ break i + usize(1); }} else {{ unit }};
            continue(i + usize(1));
        }} else {{
            break i;
        }}
    }};
''',f'''    // field {k}: skipped if it is not there
    let {q} = if ({p} < len(from)) {{
        let mark = small(read(element(from, {p})));
        if (mark == u8({97+k%26})) {{ {p} + usize(1) }} else {{ {p} }}
    }} else {{
        {p}
    }};
'''][k%4]
    s='fn packet(from: span<read,u8>) -> usize {\n    let at0 = usize(0);\n';k=0
    while s.count('\n')<n: s+=B(k);k+=1
    return H+s+f'    at{k}\n}}\n'
def report(n):
    def B(k):
        p,q=f'at{k}',f'at{k+1}'
        return [f'''    // the heading of part {k}
    let {q} = put(to, put(to, put(to, {p}, u8({65+k%26})), u8(58)), u8(32));
''',f'''    // row {k}: a price with its discount
    let base{k} = if (count > usize({k+1})) {{ price }} else {{ u32({k%50}) }};
    let cut{k} = if (base{k} > u32(1000)) {{ base{k} / u32(10) }} else {{ u32(0) }};
    let net{k} = base{k} - cut{k};
    let digit{k} = u8(net{k} % u32(10));
    let {q} = put(to, {p}, digit{k} + u8(48));
''',f'''    // a line under part {k}
    let {q} = loop (i = usize(0), at = {p}) {{
        if (i < usize({5+k%9})) {{
            let next = put(to, at, u8(45));
            continue(i + usize(1), next);
        }} else {{
            break at;
        }}
    }};
''',f'''    // the state of part {k}
    let {q} = if (price == u32({k})) {{
        put(to, {p}, u8(33))
    }} else {{
        if (count > usize({k})) {{
            let a = put(to, {p}, u8(43));
            put(to, a, u8(10))
        }} else {{
            {p}
        }}
    }};
'''][k%4]
    s='fn report(to: span<write,u8>, count: usize, price: u32) -> usize {\n    let at0 = usize(0);\n';k=0
    while s.count('\n')<n: s+=B(k);k+=1
    return H+s+f'    at{k}\n}}\n'
def fixed(n):
    # the room is checked once; the fields have fixed places; a running check value
    R=max(64,n)
    def B(k):
        p,q=f'sum{k}',f'sum{k+1}'
        return [f'''    let a{k} = read(element(from, usize({k})));
    let b{k} = read(element(from, usize({k+1})));
    let word{k} = {{ u32(a{k}) * u32(256) }} + u32(b{k});
    let {q} = {{ {p} / u32(2) }} + word{k};
''',f'''    let c{k} = read(element(from, usize({k})));
    if (c{k} > u8(127)) {{
        return {p};
    }} else {{
        unit
    }};
    store(element(to, usize({k})), small(c{k}));
    let {q} = {{ {p} % u32(65536) }} + u32(c{k});
''',f'''    let part{k} = sum(from, usize({k}), usize({k+8}));
    let {q} = {{ {p} / u32(4) }} + {{ part{k} % u32(1000) }};
''',f'''    let {q} = if ({p} > u32({k+100})) {{
        store(element(to, usize({k})), u8(1));
        {p} - u32({k})
    }} else {{
        store(element(to, usize({k})), u8(0));
        {p} + u32({k})
    }};
'''][k%4]
    s=f'fn fixed(from: span<read,u8>, to: span<write,u8>) -> u32 {{\n    if (len(from) < usize({R}) || len(to) < usize({R})) {{ return u32(0); }} else {{ unit }};\n    let sum0 = u32(0);\n';k=0
    while s.count('\n')<n: s+=B(k);k+=1
    return H+s+f'    sum{k}\n}}\n'
for f in (packet,report,fixed):
    for n in (50,100,200,300,400,500): open(f'{f.__name__}-{n}.nl','w').write(f(n))
