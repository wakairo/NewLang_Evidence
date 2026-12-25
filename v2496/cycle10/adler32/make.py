"""契約（CONTRACT.md）の Pank のソースを作る。実行： python3 make.py"""
import zlib
def blk(sig="s: span<read,u8>"):
    D="".join((f"            let i{k} = i + usize({k});\n" if k else "")+f"            let x{k} = u64(read(element(s, i{k or ''})));\n            let a{k+1} = a{k} + x{k};\n            let b{k+1} = b{k} + a{k+1};\n" for k in range(16))
    return f'''fn adler_blocks({sig}, a: u64, b: u64) -> u64 {{
    loop (i = usize(0), pa = a, pb = b) {{
        if (i > len(s)) {{ return u64(0); }} else {{ unit }};
        let left = len(s) - i;
        if (left >= usize(16)) {{
            let a0 = if (pa > u64(4294967295)) {{ pa % u64(65521) }} else {{ pa }};
            let b0 = if (pb > u64(4294967295)) {{ pb % u64(65521) }} else {{ pb }};
{D}            let j = i + usize(16);
            continue(j, a16, b16);
        }} else {{ return adler_tail(s, i, pa, pb); }}
    }}
}}
'''
core='''fn adler_join(a: u64, b: u64) -> u64 {
    let lo = a % u64(65521);
    let hi = b % u64(65521);
    let up = hi * u64(65536);
    lo + up
}

fn adler_tail(s: span<read,u8>, from: usize, a: u64, b: u64) -> u64 {
    loop (i = from, pa = a, pb = b) {
        if (i < len(s)) {
            let a0 = if (pa > u64(4294967295)) { pa % u64(65521) } else { pa };
            let b0 = if (pb > u64(4294967295)) { pb % u64(65521) } else { pb };
            let x = u64(read(element(s, i)));
            let a1 = a0 + x;
            let b1 = b0 + a1;
            continue(i + usize(1), a1, b1);
        } else {
            return adler_join(pa, pb);
        }
    }
}

'''
some='''fn adler_some(s: span<read,u8>, adler: u64) -> u64 {
    let a = adler % u64(65536);
    let hi = adler >> usize(16);
    let b = hi % u64(65536);
    if (len(s) == usize(1)) {
        let x = u64(read(element(s, usize(0))));
        let a1 = a + x;
        let a2 = if (a1 >= u64(65521)) { a1 - u64(65521) } else { a1 };
        let b1 = b + a2;
        let b2 = if (b1 >= u64(65521)) { b1 - u64(65521) } else { b1 };
        let up = b2 * u64(65536);
        return a2 + up;
    } else { unit };
    if (len(s) < usize(16)) { return adler_tail(s, usize(0), a, b); } else { unit };
    adler_blocks(s, a, b)
}

'''
z='''fn adler32_z(adler: u64, buf: Option<span<read,u8>>) -> u64 {
    match buf {
        None => { u64(1) },
        Some(s) => { adler_some(s, adler) },
    }
}

fn adler32(adler: u64, buf: Option<span<read,u8>>) -> u64 {
    adler32_z(adler, buf)
}

'''

unit = core + blk() + some + z
OPT = "Option<span<read,u8>>"


def arr(name, data):
    return f"    let {name} = Array<u8,{len(data)}>{{" + ", ".join(f"u8({c})" for c in data) + "};\n"


def write(path, text):
    open(path, "w").write(text)


b = bytes((k * 7 + 3) % 256 for k in range(40))
body = arr("t", b)
n = 0


def check(call, want):
    global body, n
    body += f"    let r{n} = {call};\n    assert(r{n} == u64({want}));\n"
    n += 1


def some_of(start, count):
    return f"{OPT}::Some(subspan(array_span(p), usize({start}), usize({count})))"


OLD = 0x11E60398
check(f"adler32(u64({OLD}), {OPT}::None)", 1)                                             # NULL：前の値を捨てて1
for a, start, count in [(1, 0, 40), (1, 0, 16), (1, 3, 15), (1, 3, 17), (1, 5, 1), (OLD, 2, 5)]:
    check(f"loan_read(t) {{ |p| adler32(u64({a}), {some_of(start, count)}) }}", zlib.adler32(b[start:start + count], a))
check(f"loan_read(t) {{ |p| adler32(u64({OLD}), {some_of(0, 0)}) }}", OLD)                  # 長さ0の有効な範囲：そのまま
check(f"loan_read(t) {{ |p| adler32(u64({OLD}), {some_of(40, 0)}) }}", OLD)
check(f"loan_read(t) {{ |p| adler32(u64(4294967295), {some_of(0, 0)}) }}", 0xE000E)
write("adler32.nl", unit + "fn main() -> unit {\n" + body + "    unit\n}\n")

none = "fn main() -> unit { unit }\n"
t3 = "    let t = Array<u8,3>{u8(97), u8(98), u8(99)};\n"
neg = {
    # 呼ぶ側
    "call_too_long": unit + "fn main() -> unit {\n" + t3 + f"    let x = loan_read(t) {{ |p| adler32(u64(1), {some_of(0, 4)}) }};\n    unit\n}}\n",
    "call_past_end": unit + "fn main() -> unit {\n" + t3 + f"    let x = loan_read(t) {{ |p| adler32(u64(1), {some_of(4, 0)}) }};\n    unit\n}}\n",
    "call_escape": unit + "fn main() -> unit {\n" + t3 + f"    let s = loan_read(t) {{ |p| {OPT}::Some(array_span(p)) }};\n    let x = adler32(u64(1), s);\n    unit\n}}\n",
    # 中身
    "none_missing": unit.replace("        None => { u64(1) },\n", "") + none,
    "one_unchecked": unit.replace("if (len(s) == usize(1)) {", "if (adler == u64(1)) {") + none,
    "tail_off_by_one": unit.replace("if (i < len(s)) {", "if (i <= len(s)) {") + none,
    "block_too_early": unit.replace("if (left >= usize(16)) {", "if (left >= usize(15)) {") + none,
    "no_reduction": unit.replace("if (pb > u64(4294967295)) { pb % u64(65521) } else { pb }", "pb") + none,
}
for k, v in neg.items():
    assert v != unit + none, k
    write(f"neg/{k}.nl", v)
write("def.nl", unit + none)
write("plain.nl", core + blk() + some + '''fn adler32_s(adler: u64, s: span<read,u8>) -> u64 { adler_some(s, adler) }

fn main() -> unit {
''' + arr("t", b) + f"    let x = loan_read(t) {{ |p| adler32_s(u64(1), array_span(p)) }};\n    assert(x == u64({zlib.adler32(b)}));\n    unit\n}}\n")
