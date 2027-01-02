from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path
from textwrap import dedent, indent
import json


ROOT = Path(__file__).resolve().parent / "originals"


def code(fragment):
    return dedent(fragment).strip()


def fn(signature, body, exported=False):
    prefix = "export(c) " if exported else ""
    return f"{prefix}fn {signature} {{\n{indent(code(body), '    ')}\n}}"


def observer(body, declarations=(), helpers=()):
    return "\n\n".join((*declarations, *helpers, fn("r_observe(flag: bool) -> u32", body, True))) + "\n"


def arms(condition, yes, no):
    yes = indent(code(yes), "    ")
    no = indent(code(no), "    ")
    return f"if ({condition}) {{\n{yes}\n}} else {{\n{no}\n}}"


def optional(value):
    return f"Option<u32>::Some({value})"


def choose(value, none, binding, some):
    none = indent(code(none), "        ")
    some = indent(code(some), "        ")
    return (
        f"match {value} {{\n"
        f"    None => {{\n{none}\n    }},\n"
        f"    Some({binding}) => {{\n{some}\n    }},\n"
        "}"
    )


def u(value):
    return f"u32({value})"


def local_ptr(local):
    return f"loan_read({local}) {{ |borrowed| ptr_from_ref(borrowed) }}"


def ptr_read(pointer):
    return f"loan_read_ptr({pointer}) {{ |borrowed| read(borrowed) }}"


def heap_allocate(types, on_success, failure_base):
    rendered = code(on_success)
    for index in reversed(range(len(types))):
        n = index + 1
        cleanup = "\n".join(
            f"deallocate(cap_{prior}, raw_{prior});" for prior in reversed(range(1, n))
        )
        none = f"{cleanup}\n{u(failure_base + n)}"
        some = f"let OneBacking {{ allocation: cap_{n}, raw: raw_{n} }} = grant_{n};\n{rendered}"
        rendered = choose(f"try_allocate_one<{types[index]}>()", none, f"grant_{n}", some)
    return rendered


def init_heap(n, ty, value):
    return code(f"""
        let fresh_{n} = into_slot<{ty}>(raw_{n});
        let life_{n} = lifetime_domain();
        let p_{n} = loan_read(life_{n}) {{ |stable|
            initialize(fresh_{n}, {value}, stable)
        }};
    """)


def terminal(pointer, cap, life, ty):
    return code(f"""
        let empty = loan_exclusive_read({life}) {{ |ending| destroy({pointer}, ending) }};
        let recovered = erase_slot<{ty}>(empty);
        finalize_domain({life});
        deallocate({cap}, recovered);
        unit
    """)


OWNER = "struct Parcel { object: ptr<u32>, origin: Allocation, life: LifetimeDomain }"


def parcel(n, allocation=None):
    origin = f"cap_{n}" if allocation is None else f"cap_{allocation}"
    return f"Parcel {{ object: p_{n}, origin: {origin}, life: life_{n} }}"


def spend(owner):
    finish = terminal("object", "origin", "life", "u32")
    return f"let Parcel {{ object, origin, life }} = {owner};\n{finish}"


CLOSE = fn("close_parcel(holding: Parcel) -> unit", spend("holding"))
RELAY = fn("pass_parcel(holding: Parcel) -> Parcel", "holding")


def close(owner, split):
    if split:
        return f"close_parcel({owner});"
    return "{\n" + indent(spend(owner), "    ") + "\n};"


def raw_release(owner):
    return code(f"""
        let OneBacking {{ allocation, raw }} = {owner};
        deallocate(allocation, raw);
        unit
    """)


@dataclass
class Case:
    identifier: str
    expected: str
    features: tuple
    sections: tuple
    reason: str
    outcomes: list


cases = []


def output(case, flat, split):
    cases.append(case)
    for name, source in (("a", flat), ("b", split)):
        (ROOT / f"{case.identifier}-{name}.nl").write_text(source, encoding="utf-8")


COMMON = ("7.1", "18.1–18.8", "19.1", "20.4", "27.4", "28.9", "31.1", "34.8")
PTR = ("4.4", "10", "10.1", "10.2", "13.7", "13.8", "17.4")
HEAP = ("3.2", "3.2a", "10.1", "13.8", "14.1", "14.3", "14.6", "26.9–26.13")
LINK = ("3.2b", "16.3.1–16.3.6", "17.1", "26.2–26.4", "26.9–26.13", "34.5")
OWN = ("4.3", "4.7", "16.1", "16.3.7", "18.1a", "18.1d", "34.2")
POINTER = "ptr_reacquire"
FOLLOW = "link_follow"
ENDS = "owner_end"
RETURNS = "owner_return"
DEPTH = "depth_at_least_three"
CONTROL = "call_in_loop_or_match"


def positive(identifier, features, sections, reason, values, releases, failure_base, flat, split):
    n = len(releases)
    assert sorted(releases) == list(range(1, n + 1))
    outcomes = []
    for flag, value in zip((False, True), values):
        outcomes.append({"flag": flag, "fail_at": 0, "value": value,
                         "allocation_attempts": n, "free": releases})
        for attempt in range(1, n + 1):
            outcomes.append({"flag": flag, "fail_at": attempt, "value": failure_base + attempt,
                             "allocation_attempts": attempt, "free": list(range(attempt - 1, 0, -1))})
    output(Case(identifier, "accept", features, COMMON + sections, reason, outcomes), flat, split)


def negative(identifier, locus, fault, sections, reason, flat, split):
    output(Case(identifier, "reject", (locus, fault), COMMON + sections, reason, []), flat, split)


ROOT.mkdir(exist_ok=False)

# P01: One actual local incarnation carried through three ordinary calls.
p01_prefix = f"let sample = {arms('flag', u(83), u(19))};\nlet p = {local_ptr('sample')};"
p01_helpers = (
    fn("outer_read(p: ptr<u32>) -> u32", "middle_read(p)"),
    fn("middle_read(p: ptr<u32>) -> u32", "actual_read(p)"),
    fn("actual_read(p: ptr<u32>) -> u32", ptr_read("p")),
)
positive("P01", (POINTER, DEPTH), PTR, "現在の同一の local と hidden stability を使う読取り。",
         (19, 83), [], 0, observer(p01_prefix + "\n" + ptr_read("p")),
         observer(p01_prefix + "\nouter_read(p)", helpers=p01_helpers))

# P02: Same target in one arm, distinct live targets in the other.
same_read = f"let x = {ptr_read('first')};\nlet y = {ptr_read('second')};\n{arms('x == y', u(203), u(227))}"
p02_prefix = f"""
    let west = u32(31);
    let east = u32(42);
    let first = {local_ptr('west')};
    let other = {local_ptr('east')};
    let second = {arms('flag', 'other', 'first')};
"""
positive("P02", (POINTER,), PTR + ("5.2", "13.5c"),
         "同じ actual と別の actual の両方を読み、値を比較。",
         (203, 227), [], 0,
         observer(code(p02_prefix) + "\n" + same_read),
         observer(code(p02_prefix) + "\ncompare_reads(first, second)",
                  helpers=(fn("compare_reads(first: ptr<u32>, second: ptr<u32>) -> u32", same_read),)))

# P03: Selected match arm copies the pointer; the unused arm performs no read.
p03_prefix = f"""
    let pigment = u32(57);
    let p = {local_ptr('pigment')};
    let marker = {arms('flag', optional(u(1)), 'Option<u32>::None')};
"""
positive("P03", (POINTER, CONTROL), PTR + ("26.9", "26.24"),
         "選ばれた Some の内側だけで live local の読取り。",
         (28, 57), [], 0,
         observer(code(p03_prefix) + "\n" + choose("marker", u(28), "present", ptr_read("p"))),
         observer(code(p03_prefix) + "\n" + choose("marker", u(28), "present", "read_pigment(p)"),
                  helpers=(fn("read_pigment(p: ptr<u32>) -> u32", ptr_read("p")),)))


def p04(split):
    current = "read_beacon(p)" if split else ptr_read("p")
    loop_body = f"let current = {current};\n" + arms("again", "continue(false);", "break current;")
    body = f"let beacon = {arms('flag', u(156), u(147))};\nlet p = {local_ptr('beacon')};\n"
    body += f"loop (again = flag) {{\n{indent(loop_body, '    ')}\n}}"
    return observer(body, helpers=(fn("read_beacon(p: ptr<u32>) -> u32", ptr_read("p")),) if split else ())


positive("P04", (POINTER, CONTROL), PTR + ("27.5–27.8", "34.9"),
         "同じ live local を周ごとに読む。backedge は真から偽への一回。",
         (147, 156), [], 0, p04(False), p04(True))

WIRE = "struct Wire { forward: Option<ptr<Wire>>, stamp: u32 }"
GET_FORWARD = fn("get_forward(head: ref<read,Wire>) -> Option<ptr<Wire>>", "read(head@forward)")


def wire_value(next_ptr, stamp):
    return f"Wire {{ forward: {next_ptr}, stamp: {stamp} }}"


def linked(pointer):
    return f"Option<ptr<Wire>>::Some({pointer})"


def wire_ref(pointer, root_index, mode, body):
    rendered = f"let actual = ref_from_ptr({mode}, {pointer}, stable);\n{body}"
    return f"loan_read(life_{root_index}) {{ |stable|\n{indent(rendered, '    ')}\n}}"


def graph(count, labels, order, failure_base, operation):
    init = []
    for n in reversed(range(1, count + 1)):
        init.append(init_heap(n, "Wire", wire_value(*labels[n])))
    finish = []
    for n in order:
        finish.append("{\n" + indent(terminal(f"p_{n}", f"cap_{n}", f"life_{n}", "Wire"), "    ") + "\n};")
    return heap_allocate(
        ["Wire"] * count,
        "\n".join((*init, f"let result = {operation};", *finish, "result")),
        failure_base,
    )


NIL = "Option<ptr<Wire>>::None"


def graph_pair(mode, split):
    read_link = "get_forward(actual)" if split else "read(actual@forward)"
    first = wire_ref("p_1", 1, "read", read_link)
    helpers = (GET_FORWARD,) if split else ()
    if mode == 5:
        labels = {1: (arms("flag", linked("p_2"), NIL), u(89)), 2: (NIL, u(119))}
        target = wire_ref("target", 2, "read", "read(actual@stamp)")
        result = graph(2, labels, (2, 1), 500, choose(first, u(105), "target", target))
    elif mode == 6:
        labels = {1: (linked("p_2"), u(97)), 2: (NIL, u(103))}
        new_value = arms("flag", u(169), u(142))
        target = wire_ref("target", 2, "write", f"let former = replace(actual@stamp, {new_value});\nread(actual@stamp)")
        result = graph(2, labels, (1, 2), 600, choose(first, u(106), "target", target))
    else:
        labels = {1: (linked("p_2"), u(127)), 2: (linked("p_3"), u(143)),
                  3: (NIL, arms("flag", u(219), u(212)))}
        middle = wire_ref("middle", 2, "read", read_link)
        leaf = wire_ref("leaf", 3, "read", "read(actual@stamp)")
        result = graph(3, labels, (2, 3, 1), 700,
                       choose(first, u(107), "middle", choose(middle, u(117), "leaf", leaf)))
    if split:
        helpers += (fn("follow_route(flag: bool) -> u32", result),)
        if mode == 7:
            helpers += (fn("open_route(flag: bool) -> u32", "follow_route(flag)"),)
            return observer("open_route(flag)", declarations=(WIRE,), helpers=helpers)
        return observer("follow_route(flag)", declarations=(WIRE,), helpers=helpers)
    return observer(result, declarations=(WIRE,))


for mode, reason, expected, freeing in (
    (5, "実行時に None 又は一つの実リンクを選び、target Domain で読取り。", (105, 119), [2, 1]),
    (6, "実リンクで得た target を write 再貸出し、実フィールドを置換して読む。", (142, 169), [1, 2]),
    (7, "二つの実リンクを順に読み、独立した三つの Domain を照合。", (212, 219), [2, 3, 1]),
):
    features = (FOLLOW, DEPTH, CONTROL) if mode == 7 else (FOLLOW, CONTROL)
    positive(f"P{mode:02}", features, HEAP + LINK, reason,
             expected, freeing, mode * 100, graph_pair(mode, False), graph_pair(mode, True))


def p08(split):
    tail = "pass_outer(seed)" if split else "seed"
    body = f"""
        {init_heap(1, "u32", u(180))}
        let seed = {parcel(1)};
        let carried = {tail};
        {close("carried", split)}
        {arms("flag", u(183), u(181))}
    """
    helpers = (
        CLOSE,
        fn("pass_outer(holding: Parcel) -> Parcel", "pass_middle(holding)"),
        fn("pass_middle(holding: Parcel) -> Parcel", "pass_parcel(holding)"),
        RELAY,
    ) if split else ()
    return observer(heap_allocate(["u32"], body, 800), (OWNER,), helpers)


positive("P08", (ENDS, RETURNS, DEPTH, CONTROL), HEAP + OWN,
         "確保成功の Some 内で元の持ち主を三段移転し、一回だけ終端。",
         (181, 183), [1], 800, p08(False), p08(True))


def p09(split):
    relay = "pass_parcel(front)" if split else "front"
    yes = f"{close('carried', split)}\n{close('rear', split)}\nu32(191)"
    no = f"{close('rear', split)}\n{close('carried', split)}\nu32(193)"
    body = "\n".join((init_heap(1, "u32", u(22)), init_heap(2, "u32", u(25)),
                      f"let front = {parcel(1)};", f"let rear = {parcel(2)};",
                      f"let carried = {relay};", arms("flag", yes, no)))
    helpers = (CLOSE, RELAY) if split else ()
    return observer(heap_allocate(["u32", "u32"], body, 900), (OWNER,), helpers)


case09 = Case("P09", "accept", (ENDS, RETURNS, CONTROL), COMMON + HEAP + OWN,
              "独立した二つの持ち主を、実行時の選択に応じて逆順または正順で終端。", [])
for flag, value, freeing in ((False, 193, [2, 1]), (True, 191, [1, 2])):
    case09.outcomes.extend((
        {"flag": flag, "fail_at": 0, "value": value, "allocation_attempts": 2, "free": freeing},
        {"flag": flag, "fail_at": 1, "value": 901, "allocation_attempts": 1, "free": []},
        {"flag": flag, "fail_at": 2, "value": 902, "allocation_attempts": 2, "free": [1]},
    ))
output(case09, p09(False), p09(True))


def p10(split):
    tag = arms("flag", optional(u(69)), "Option<u32>::None")
    yes = "pass_parcel(seed)" if split else "{ let forwarded = seed; forwarded }"
    body = "\n".join((init_heap(1, "u32", u(232)), f"let seed = {parcel(1)};",
                      f"let tag = {tag};", f"let delivered = {choose('tag', 'seed', 'present', yes)};",
                      close("delivered", False), arms("flag", u(211), u(209))))
    return observer(heap_allocate(["u32"], body, 1000), (OWNER,), (RELAY,) if split else ())


positive("P10", (RETURNS, CONTROL), HEAP + OWN + ("18.1e", "26.24–26.26"),
         "同じ元の持ち主を実行時 match の正常結果として受け取り、両腕とも一度移す。",
         (209, 211), [1], 1000, p10(False), p10(True))


def p11(split):
    init_value = arms("flag", u(273), u(245))
    body = "\n".join((init_heap(1, "u32", init_value),
                      "let actual_value = loan_read(life_1) { |stable| let actual = ref_from_ptr(read, p_1, stable); read(actual) };",
                      f"let holding = {parcel(1)};", close("holding", split), "actual_value"))
    return observer(heap_allocate(["u32"], body, 1100), (OWNER,), (CLOSE,) if split else ())


positive("P11", (ENDS, CONTROL), HEAP + OWN,
         "観測値を Copy して貸出を閉じてから、元の owner を終端。",
         (245, 273), [1], 1100, p11(False), p11(True))


def p12(split):
    select = arms("flag", "{ " + raw_release("late") + " }; early",
                  "{ " + raw_release("early") + " }; late")
    helpers = (fn("pick_grant(early: OneBacking, late: OneBacking, flag: bool) -> OneBacking", select),) if split else ()
    result = "pick_grant(early, late, flag)" if split else select
    body = choose("try_allocate_one<u32>()", u(1201), "early", choose(
        "try_allocate_one<u32>()", "{ " + raw_release("early") + " };\nu32(1202)", "late",
        f"let chosen = {result};\n{{ {raw_release('chosen')} }};\n" + arms("flag", u(283), u(281))))
    return observer(body, helpers=helpers)


case12 = Case("P12", "accept", (ENDS, RETURNS, CONTROL), COMMON + HEAP + ("18.1e",),
              "二つの元の pre-slot grant の一方を返し、選ばなかった実全範囲を先に解放。", [])
for flag, value, freeing in ((False, 281, [1, 2]), (True, 283, [2, 1])):
    case12.outcomes.extend((
        {"flag": flag, "fail_at": 0, "value": value, "allocation_attempts": 2, "free": freeing},
        {"flag": flag, "fail_at": 1, "value": 1201, "allocation_attempts": 1, "free": []},
        {"flag": flag, "fail_at": 2, "value": 1202, "allocation_attempts": 2, "free": [1]},
    ))
output(case12, p12(False), p12(True))

# All negatives use the same ABI entry as the corresponding flat/split partner.
# The observation for a negative ends with checking and deciding C emission.

call_fault = "caller"
body_fault = "body"


def n01(split):
    expired = f"let p = {{ let former = u32(78); {local_ptr('former')} }};"
    bad = "read_mark(p)" if split else ptr_read("p")
    return observer(expired + "\n" + arms("flag", bad, u(11)),
                    helpers=(fn("read_mark(p: ptr<u32>) -> u32", ptr_read("p")),) if split else ())


negative("N01", call_fault, "use_after_end", PTR,
         "元の local 終了後にも残る ptr を、真の辺で ordinary 再貸出しようとする。",
         n01(False), n01(True))


def n02(split):
    body = "\n".join((init_heap(1, "u32", u(26)), f"let holding = {parcel(1)};",
                      close("holding", split), arms("flag", close("holding", split) + "\nu32(12)", u(12))))
    return observer(heap_allocate(["u32"], body, 1300), (OWNER,), (CLOSE,) if split else ())


negative("N02", call_fault, "double_end", HEAP + OWN,
         "最初の終端で消費した束縛を、真の辺でもう一回終端へ渡す。",
         n02(False), n02(True))


def n03(split):
    body = "\n".join((init_heap(1, "u32", u(37)), f"let holding = {parcel(1)};",
                      arms("flag", "return u32(13);", close("holding", split) + "\nu32(13)")))
    return observer(heap_allocate(["u32"], body, 1400), (OWNER,), (CLOSE,) if split else ())


negative("N03", call_fault, "owner_leak", HEAP + OWN + ("27.9",),
         "正しい終端を呼ばずに caller が所有する実 package を残して早期退出。",
         n03(False), n03(True))


def n04(split):
    yes = "\n".join((f"let first = {parcel(1, 2)};", f"let second = {parcel(2, 1)};",
                     close("first", split), close("second", split), u(14)))
    no = "\n".join((f"let first = {parcel(1)};", f"let second = {parcel(2)};",
                    close("first", split), close("second", split), u(14)))
    body = "\n".join((init_heap(1, "u32", u(14)), init_heap(2, "u32", u(15)), arms("flag", yes, no)))
    return observer(heap_allocate(["u32", "u32"], body, 1500), (OWNER,), (CLOSE,) if split else ())


negative("N04", call_fault, "backing_mismatch", HEAP + OWN,
         "同じ型の二つの元の Allocation を真の辺で交換して terminal へ渡す。回収範囲と一致しない。",
         n04(False), n04(True))


def n05(split):
    operation = "set_marker(actual)" if split else "store(actual, u32(35))"
    body = f"let marker = u32(21);\n{arms('flag', f'loan_read(marker) {{ |actual| {operation} }}; u32(15)', u(15))}"
    helper = fn("set_marker(actual: ref<write,u32>) -> unit", "store(actual, u32(35))")
    return observer(body, helpers=(helper,) if split else ())


negative("N05", call_fault, "write_without_authority", ("11.2", "11.4", "13.8", "17.4", "31.1"),
         "write が必要な位置へ read 貸出を渡す。ヘルパー自身の write 形式は正当。",
         n05(False), n05(True))


def n06(split):
    leaked = arms("flag", "return u32(16);", close("holding", False) + "\nu32(16)")
    body = "\n".join((init_heap(1, "u32", u(55)), f"let holding = {parcel(1)};",
                      "leave_early(holding, flag)" if split else leaked))
    helpers = (fn("leave_early(holding: Parcel, flag: bool) -> u32", leaked),) if split else ()
    return observer(heap_allocate(["u32"], body, 1600), (OWNER,), helpers)


negative("N06", body_fault, "owner_leak", HEAP + OWN + ("27.9",),
         "正しく移転した実 package を callee が受け取るが、その早期退出に terminal が無い。",
         n06(False), n06(True))


def n07(split):
    broken = f"let divisor = {arms('flag', u(0), u(3))};\nu32(129) / divisor"
    return observer("unguarded_quotient(flag)" if split else broken,
                    helpers=(fn("unguarded_quotient(flag: bool) -> u32", broken),) if split else ())


negative("N07", body_fault, "arithmetic_precondition", ("5.2", "5.4", "8.1", "34.7"),
         "入口で許される bool の一方で、関数内で選んだ除数が 0 になる。",
         n07(False), n07(True))


def n08(split):
    yes = "store(alias, u32(0));\nlet later = read(visible);\nu32(24) / later"
    guarded = f"let before = read(visible);\n{arms('flag && before != u32(0)', yes, u(18))}"
    inside = "use_current(actual, actual, flag)" if split else "let visible = actual;\nlet alias = actual;\n" + guarded
    body = "let counter = u32(6);\nloan_write(counter) { |actual|\n" + indent(inside, "    ") + "\n}"
    helper = fn("use_current(visible: ref<write,u32>, alias: ref<write,u32>, flag: bool) -> u32", guarded)
    return observer(body, helpers=(helper,) if split else ())


negative("N08", body_fault, "stale_aliased_value", ("5.4", "7.4", "11.2", "13.5a–13.5c", "17.4", "18.7", "34.7"),
         "非排他的な二つの名前が同じ実 place を指す。別名で 0 を書いた後の値に旧 nonzero fact は使えない。",
         n08(False), n08(True))


def n09(split):
    illegal_end = code("""
        let vacant = loan_read(life) { |stable|
            let actual = ref_from_ptr(read, object, stable);
            let vacant = loan_exclusive_read(life) { |ending| destroy(object, ending) };
            let observed = read(actual);
            vacant
        };
        let recovered = erase_slot<u32>(vacant);
        finalize_domain(life);
        deallocate(origin, recovered);
        unit
    """)
    parts = ("let Parcel { object, origin, life } = holding;\n"
             + arms("flag", illegal_end, terminal("object", "origin", "life", "u32")))
    bad = "end_overlapping(holding, flag);" if split else "{\n" + indent(parts, "    ") + "\n};"
    body = "\n".join((init_heap(1, "u32", u(62)), f"let holding = {parcel(1)};", bad, u(19)))
    helpers = (fn("end_overlapping(holding: Parcel, flag: bool) -> unit", parts),) if split else ()
    return observer(heap_allocate(["u32"], body, 1700), (OWNER,), helpers)


negative("N09", body_fault, "end_with_live_loan", HEAP + OWN + ("12", "13.3–13.5", "14.3"),
         "実 Domain の ordinary 貸出と actual ref が続く間に、同じ Domain に排他的終了を要求。",
         n09(False), n09(True))


def n10(split):
    illegal = choose("try_allocate_one<u32>()", u(1801), "_", u(20))
    legal = choose("try_allocate_one<u32>()", u(1801), "owned", "{ " + raw_release("owned") + " }; u32(20)")
    both = arms("flag", illegal, legal)
    return observer("discard_some(flag)" if split else both,
                    helpers=(fn("discard_some(flag: bool) -> u32", both),) if split else ())


negative("N10", body_fault, "discard_non_discardable_payload", ("3.2a", "4.3", "26.10", "26.13"),
         "真の辺で実 OneBacking を Some(_) で捨てる。失敗の None には責務が無い。",
         n10(False), n10(True))

positive_cases = [case for case in cases if case.expected == "accept"]
negative_cases = [case for case in cases if case.expected == "reject"]
counts = Counter(feature for case in positive_cases for feature in case.features)
loci = Counter(case.features[0] for case in negative_cases)
faults = {case.features[1] for case in negative_cases}
assert len(positive_cases) == 12 and len(negative_cases) == 10 and len(faults) >= 6
assert loci == {"caller": 5, "body": 5}
assert all(counts[feature] >= minimum for feature, minimum in (
    (POINTER, 4), (FOLLOW, 3), (ENDS, 3), (RETURNS, 3), (DEPTH, 3), (CONTROL, 3)
))
oracle = {
    "baseline": "755ffe8b74492e5d4f9afc084d890b9df144df9f",
    "spec": "docs/reference/NewLang_v0_spec.md",
    "errata": "docs/reference/NewLang_Minus_0_7_Errata.md",
    "inputs": "C export r_observe(bool), false and true. A5 applies to the common measurement entry.",
    "allocation_observation": "One-based allocation attempt identities. Each failed attempt creates no live grant.",
    "positive_axes": dict(counts),
    "negative_loci": dict(loci),
    "negative_fault_kinds": len(faults),
    "cases": [asdict(case) for case in cases],
}
(ROOT / "oracle.json").write_text(json.dumps(oracle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
