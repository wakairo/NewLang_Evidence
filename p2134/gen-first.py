from pathlib import Path

folder = Path("controls")
prefix = """struct PacketMode { kind: u8, route: u8 }

fn main() -> unit {
    let lookup = Array<Option<u8>,4>{
        Option<u8>::None, Option<u8>::None,
        Option<u8>::Some(u8(53)), Option<u8>::None
    };
    let packet = PacketMode { route: u8(144), kind: u8(37) };
    loan_read(lookup) { |window|
        let decision = match read(array_element(window, usize(2))) {
            None => { u8(19) },
            Some(selected) => {
                loan_write(packet@route) { |dest|
                    replace(dest, selected);
                    unit
                };
                selected
            },
        };
        decision;
        unit
    };
"""
named = """    let active_route = packet@route;
    let source_kind = packet@kind;
    active_route;
    source_kind;
"""
first_direct = """    packet@route;
    let source_kind = packet@kind;
    source_kind;
"""
second_direct = """    let active_route = packet@route;
    packet@kind;
    active_route;
"""
bare = "    packet@route;\n    packet@kind;\n"
array_item = """    let lookup = Array<Option<u8>,4>{
        Option<u8>::None, Option<u8>::None,
        Option<u8>::Some(u8(53)), Option<u8>::None
    };
"""
dst_item = "    let packet = PacketMode { route: u8(144), kind: u8(37) };\n"
dst_first = prefix.replace(array_item + dst_item, dst_item + array_item)
assert dst_first != prefix
end = "    unit\n}\n"
nominal_many = """struct Receipt<T> { mark: u8, count: T }

fn main() -> unit {
    let record = Receipt<usize>{mark: u8(21), count: usize(1097)};
    let Receipt<usize>{mark, count} = record;
    let tag = mark;
    let for_log = count;
    let for_budget = count;
    unit
}
"""
for name, value in {
    "named-some": prefix + named + end,
    "named-none": prefix.replace("usize(2)", "usize(3)") + named + end,
    "mixed-first-direct": prefix + first_direct + end,
    "mixed-second-direct": prefix + second_direct + end,
    "both-direct-some": prefix + bare + end,
    "both-direct-none-dst-first": dst_first.replace("usize(2)", "usize(3)") + bare + end,
    "direct-duplicate-field": prefix + "    packet@route;\n    packet@route;\n" + end,
    "direct-wrong-root": prefix + "    packet@route;\n    lookup@kind;\n" + end,
    "direct-index-bounds": prefix.replace("usize(2)", "usize(4)") + bare + end,
    "mixed-missing-discard": prefix + second_direct.replace("    active_route;\n", "") + end,
    "mixed-wrong-discard": prefix + second_direct.replace("    active_route;\n", "    packet;\n") + end,
    "nominal-fanout-control": nominal_many,
}.items():
    (folder / f"{name}.nl").write_text(value)
