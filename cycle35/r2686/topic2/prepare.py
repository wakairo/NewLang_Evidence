from collections import Counter
from pathlib import Path
import json
from textwrap import dedent, indent

ROOT = Path(__file__).resolve().parent
ORIGINALS = ROOT / "originals"


def clean(body):
    return dedent(body).strip()


def scope(body):
    return "{\n" + indent(clean(body), "    ") + "\n}"


def on(condition, yes, no):
    return f"if ({condition}) {scope(yes)} else {scope(no)}"


def attempt(length, failure, binding, success):
    none_arm = indent("None => " + scope(failure) + ",", "    ")
    some_arm = indent(f"Some({binding}) => " + scope(success) + ",", "    ")
    return "\n".join((f"match try_heap_array<u32>({length}) {{", none_arm, some_arm, "}"))


def declaration(signature, body):
    return f"fn {signature} {scope(body)}"


def source(body, declarations=()):
    assembled = "\n\n".join((*declarations, "export(c) " + declaration("r_observe(flag: bool) -> u32", body)))
    level = 0
    result = []
    for line in assembled.splitlines():
        stripped = line.strip()
        if stripped:
            leading_close = int(stripped.startswith("}"))
            result.append("    " * (level - leading_close) + stripped)
        else:
            result.append("")
        level += line.count("{") - line.count("}")
        assert level >= 0
    assert level == 0
    return "\n".join(result) + "\n"


def start(n, failure, body):
    return attempt(n, f"u32({failure})", "seed", body)


def typed_pick(when_false, when_true, ty="usize"):
    return f"if (flag) {{ {ty}({when_true}) }} else {{ {ty}({when_false}) }}"


def loan(mode, place, binder, body):
    return f"loan_{mode}({place}) {{ |{binder}|\n{indent(clean(body), '    ')}\n}}"


def loop(parameters, body):
    return f"loop ({parameters}) {scope(body)}"


def put_first(place, value):
    return loan("write", place, "editing", f"""
        let buf = array_span(editing);
        if (usize(0) < len(buf)) {{ store(element(buf, usize(0)), {value}) }} else {{ unit }}
    """)


def read_first(place):
    return loan("read", place, "viewing", """
        let buf = array_span(viewing);
        if (usize(0) < len(buf)) { read(element(buf, usize(0))) } else { u32(0) }
    """)


def finish(place):
    return f"let value = {read_first(place)};\nrelease_heap({place});\nbreak value;"


def append_body(array_ref, position, payload, advance):
    return clean(f"""
        let lane = array_span({array_ref});
        let at = {position};
        if (at < len(lane)) {{
            store(element(lane, at), {payload});
            {advance}
        }} else {{ unit }}
    """)


def read_score(array_ref, used_expr):
    # Both reads are newly bounded. The encoded result checks the count and
    # that elements at the beginning and end survive a successful copy.
    return clean(f"""
        let window = array_span({array_ref});
        let count = {used_expr};
        if (usize(0) < count && count <= usize(12)) {{
            let last = count - usize(1);
            if (last < len(window) && usize(0) < len(window)) {{
                let a = read(element(window, usize(0)));
                let b = read(element(window, last));
                if (a <= u32(60) && b <= u32(60)) {{
                    let count_code = u32(count) * u32(1000);
                    let leading = a * u32(64);
                    let base = count_code + leading;
                    base + b
                }} else {{ u32(9908) }}
            }} else {{ u32(9907) }}
        }} else {{ u32(0) }}
    """)


COMMON = ("3.2c", "4.7", "6.1", "7.1", "13.7–13.8", "19.1", "20.4", "25.6", "25.9",
          "26.9–26.13", "26.26a", "27.3–27.9", "31.1", "34.6", "34.9", "追記1–5")
PRODUCT = ("4.5", "16.1–16.3.7", "17.1", "17.4")
NUMERIC = ("5.2", "5.6", "7.4", "34.7")
LOCAL = "unchanged_owner"
CHANGE = "different_length"
KEEPS = "oom_keeps_owner"
CARRIER = "array_and_number_product"
CONTROL = "exit_or_multiple_continue"
PAIR = "direct_and_helper"
GROW = "append_and_grow"

GROWTH = "struct Logbook { data: HeapArray<u32>, filled: usize }"
TWIN = "struct Duplex { left: HeapArray<u32>, right: HeapArray<u32>, reference: u32 }"
GAUGE = "struct Gauge { data: HeapArray<u32>, oracular: u32 }"


def p01():
    update = loan("write", "current", "writer", """
        let view = array_span(writer);
        if (usize(0) < len(view)) {
            let cell = element(view, usize(0));
            let before = read(cell);
            if (before <= u32(240)) { store(cell, before + u32(7)) } else { unit }
        } else { unit }
    """)
    repeated = loop(f"current = seed, remaining = {typed_pick(2, 3)}",
                    on("usize(0) < remaining", update + ";\ncontinue(current, remaining - usize(1));",
                       "break current;"))
    body = f"let received = {repeated};\nlet value = {read_first('received')};\nrelease_heap(received);\nvalue"
    return source(start(typed_pick(1, 2), 8101, body))


def raw_switch(owner, requested, payload):
    success = loan("write", owner, "writer", f"""
        let previous = replace(writer, fresh);
        release_heap(previous);
        let buf = array_span(writer);
        if (usize(0) < len(buf)) {{ store(element(buf, usize(0)), {payload}) }} else {{ unit }}
    """)
    return attempt(requested, owner, "fresh", success + f";\n{owner}")


def p02(split):
    n = on("usize(1) < remaining", "usize(5)", "usize(3)")
    mark = on("usize(1) < remaining", "u32(83)", "u32(89)")
    helpers = ()
    inline = raw_switch("current", "requested", "token")
    if split:
        helpers = (declaration("switch_cell(current: HeapArray<u32>, requested: usize, token: u32) -> HeapArray<u32>", inline),)
        update = "switch_cell(current, requested, token)"
    else:
        update = inline
    work = "\n".join((f"let requested = {n};", f"let token = {mark};",
                      f"let carried = {update};", "continue(carried, remaining - usize(1));"))
    repeat = loop(f"current = seed, remaining = {typed_pick(1, 2)}",
                  on("usize(0) < remaining", work, finish("current")))
    return source(start(typed_pick(1, 2), 8201, put_first("seed", "u32(47)") + ";\n" + repeat), helpers)


def copy_into(next_owner, origin):
    return loan("write", next_owner, "destination", f"""
        let written = array_span(destination);
        let source_span = array_span({origin});
        if (len(source_span) <= len(written)) {{
            copy_elements(subspan(written, usize(0), len(source_span)), source_span);
            true
        }} else {{ false }}
    """)


def grow_logbook(origin):
    change = f"""
        let copied = {copy_into('larger', origin + '@data')};
        if (copied) {{
            let displaced = replace({origin}@data, larger);
            release_heap(displaced);
            unit
        }} else {{
            release_heap(larger)
        }}
    """
    return "\n".join((
        f"let capacity = {{ let snapshot = array_span({origin}@data); len(snapshot) }};",
        on("capacity < usize(12)", attempt("capacity + usize(1)", "unit", "larger", change), "unit"),
    ))


def p03(split):
    helpers = [GROWTH]
    if split:
        helpers.append(declaration("grow_log(book: ref<write,Logbook>) -> unit", grow_logbook("book")))
        change = "grow_log(book)"
    else:
        change = grow_logbook("book")
    try_grow = loan("write", "state", "book", change)
    append = loan("write", "state", "book", append_body(
        "book@data", "read(book@filled)", "marker", "store(book@filled, at + usize(1))"
    ))
    has_room = loan("read", "state", "book", """
        let buffer = array_span(book@data);
        let count = read(book@filled);
        count < len(buffer)
    """)
    work = "\n".join((
        f"let marker = {on('remaining == usize(1)', 'u32(37)', 'u32(12)')};",
        f"let room = {has_room};",
        on("room", append + ";\ncontinue(state, remaining - usize(1));",
           try_grow + ";\n" + append + ";\ncontinue(state, remaining - usize(1));"),
    ))
    inspect = loan("read", "state", "book", read_score("book@data", "read(book@filled)"))
    stop = f"let result = {inspect};\nlet Logbook {{ data, filled }} = state;\nrelease_heap(data);\nbreak result;"
    repeat = loop(f"state = initial, remaining = {typed_pick(3, 4)}", on("usize(0) < remaining", work, stop))
    return source(start(typed_pick(1, 2), 8301, "let initial = Logbook { data: seed, filled: usize(0) };\n" + repeat), helpers)


def p04():
    copy = loan("read", "current", "saved", copy_into("larger", "saved"))
    move = f"""
        let copied = {copy};
        if (copied) {{ release_heap(current); larger }} else {{ release_heap(larger); current }}
    """
    choose = on("used < capacity", "current",
                on("capacity < usize(12)", attempt("capacity + usize(2)", "current", "larger", move), "current"))
    write = loan("write", "chosen", "writer", """
        let buf = array_span(writer);
        if (used < len(buf)) {
            store(element(buf, used), mark);
            used + usize(1)
        } else { used }
    """)
    work = f"""
        let capacity = loan_read(current) {{ |viewing| len(array_span(viewing)) }};
        let chosen = {choose};
        let mark = {on("remaining == usize(1)", "u32(53)", "u32(17)")};
        let new_used = {write};
        continue(chosen, new_used, remaining - usize(1));
    """
    inspect = loan("read", "current", "viewing", read_score("viewing", "used"))
    stop = f"let value = {inspect};\nrelease_heap(current);\nbreak value;"
    repeat = loop(f"current = seed, used = usize(0), remaining = {typed_pick(4, 5)}",
                  on("usize(0) < remaining", work, stop))
    return source(start(typed_pick(1, 2), 8401, repeat))


def p05():
    change = raw_switch("current", "requested", "u32(65)")
    iterate = on("remaining == usize(1)",
                 f"let requested = {typed_pick(1, 0)};\nlet carried = {change};\ncontinue(carried, usize(0));",
                 "continue(current, remaining - usize(1));")
    repeat = loop(f"current = seed, remaining = {typed_pick(1, 2)}",
                  on("usize(0) < remaining", iterate, finish("current")))
    return source(start(typed_pick(3, 4), 8501, put_first("seed", "u32(51)") + ";\n" + repeat))


def p06():
    swap = loan("write", "state", "box", """
        let discarded = replace(box@right, fresh);
        release_heap(discarded);
        let target = array_span(box@right);
        if (usize(0) < len(target)) { store(element(target, usize(0)), u32(67)) } else { unit }
    """)
    action = attempt(typed_pick(4, 6), "unit", "fresh", swap)
    checksum = loan("read", "received", "box", """
        let a = array_span(box@left);
        let b = array_span(box@right);
        if (usize(0) < len(a) && usize(0) < len(b)) {
            let first = read(element(a, usize(0)));
            let second = read(element(b, usize(0)));
            if (first == read(box@reference)) { second } else { u32(9906) }
        } else { u32(9905) }
    """)
    # Each replacement uses a different capacity than the immediately preceding
    # success on a given input; keep one inner replacement opportunity.
    body = on("remaining == usize(1)", f"{action};\ncontinue(state, usize(0));",
              on("usize(1) < remaining", "continue(state, remaining - usize(1));", "break state;"))
    repeated = loop(f"state = initial, remaining = {typed_pick(1, 2)}", body)
    both = "\n".join((
        f"let anchor = {typed_pick(41, 43, 'u32')};",
        put_first("seed", "anchor") + ";",
        put_first("other", "u32(61)") + ";",
        "let initial = Duplex { left: seed, right: other, reference: anchor };",
        f"let received = {repeated};",
        f"let value = {checksum};",
        "let Duplex { left, right, reference } = received;",
        "release_heap(right);",
        "release_heap(left);",
        "value",
    ))
    second = attempt(typed_pick(1, 2), "release_heap(seed);\nu32(8602)", "other", both)
    return source(start(typed_pick(2, 3), 8601, second), (TWIN,))


def p07():
    failed = f"let previous = {read_first('current')};\nrelease_heap(current);\nreturn previous;"
    successful = "\n".join((
        put_first("fresh", "u32(79)") + ";", "release_heap(current);",
        on("flag", f"let output = {read_first('fresh')};\nrelease_heap(fresh);\nreturn output;",
           "continue(fresh, remaining - usize(1));"),
    ))
    # The only call path that can still continue has two changes, of size 5
    # followed by size 3. The other path returns directly from the first step.
    requested = on("usize(1) < remaining", "usize(5)", "usize(3)")
    work = attempt(requested, failed, "fresh", successful)
    repeated = loop(f"current = seed, remaining = {typed_pick(2, 1)}",
                    on("usize(0) < remaining", work, finish("current")))
    return source(start(typed_pick(1, 2), 8701, put_first("seed", "u32(71)") + ";\n" + repeated))


def p08():
    work = loan("write", "meter", "gauge", """
        let cells = array_span(gauge@data);
        if (usize(0) < len(cells)) {
            store(element(cells, usize(0)), mark);
            store(gauge@oracular, mark)
        } else { unit }
    """)
    iterate = on("remaining == usize(1)",
                 f"let mark = {typed_pick(101, 103, 'u32')};\n{work};\ncontinue(meter, usize(0));",
                 f"let mark = u32(99);\n{work};\ncontinue(meter, remaining - usize(1));")
    repeat = loop(f"meter = entry, remaining = {typed_pick(2, 3)}",
                  on("usize(0) < remaining", iterate, "break meter;"))
    observe = loan("read", "received", "gauge", """
        let cells = array_span(gauge@data);
        let expected = read(gauge@oracular);
        if (usize(0) < len(cells)) {
            let actual = read(element(cells, usize(0)));
            if (actual == expected) { actual } else { u32(9904) }
        } else { u32(0) }
    """)
    body = f"""
        let entry = Gauge {{ data: seed, oracular: u32(0) }};
        let received = {repeat};
        let result = {observe};
        let Gauge {{ data, oracular }} = received;
        release_heap(data);
        result
    """
    return source(start(typed_pick(2, 4), 8801, body), (GAUGE,))


def n01():
    later = loan("read", "current", "reader", """
        let active = array_span(reader);
        if (index < baseline_length) {
            read(element(active, index))
        } else { u32(0) }
    """)
    first_read = loan("read", "current", "reader", """
        let active = array_span(reader);
        if (index < len(active)) {
            read(element(active, index))
        } else { u32(0) }
    """)
    change = loan("write", "current", "editor", "release_heap(replace(editor, small))")
    advance = attempt(typed_pick(0, 1), "release_heap(current);\nbreak seen;", "small",
                      change + ";\ncontinue(current, usize(0));")
    before = on("remaining == usize(1)", f"let seen = {first_read};\n{advance}",
                "continue(current, remaining - usize(1));")
    iterate = on("remaining == usize(0)", f"let item = {later};\nrelease_heap(current);\nbreak item;", before)
    initial = f"""
        let index = {typed_pick(1, 2)};
        let baseline_length = loan_read(seed) {{ |viewing| len(array_span(viewing)) }};
        {loop(f"current = seed, remaining = {typed_pick(1, 2)}", iterate)}
    """
    return source(start(typed_pick(3, 4), 9101, initial))


def delay_fault(bad, before="continue(current, remaining - usize(1));"):
    return loop(f"current = seed, remaining = {typed_pick(1, 2)}",
                on("usize(0) < remaining", before, bad))


def n02():
    borrowed = loan("write", "current", "editor", """
        let retained = array_span(editor);
        release_heap(replace(editor, replacement));
        len(retained)
    """)
    body = attempt(typed_pick(1, 2), "release_heap(current);\nbreak u32(0);", "replacement",
                   f"{borrowed};\nrelease_heap(current);\nbreak u32(0);")
    repeated = delay_fault(body)
    return source(start(typed_pick(3, 5), 9201, repeated))


def n03():
    bad_exit = on("flag", "break u32(9303);", "release_heap(current);\nbreak u32(0);")
    return source(start(typed_pick(2, 3), 9301,
                        delay_fault(bad_exit)))


def n04():
    failure = "release_heap(current);\nrelease_heap(current);\nbreak u32(0);"
    return source(start(typed_pick(1, 3), 9401,
                        delay_fault(failure)))


def n05():
    sink = declaration("terminate_move(owned: HeapArray<u32>) -> unit", "release_heap(owned)")
    failure = "terminate_move(current);\nbreak " + read_first("current") + ";"
    return source(start(typed_pick(2, 6), 9501,
                        delay_fault(failure)),
                  (sink,))


def n06():
    operation = loan("write", "current", "editor", """
        let before = {
            let then_live = array_span(editor);
            if (usize(0) < len(then_live)) { read(element(then_live, usize(0))) } else { u32(0) }
        };
        if (before != u32(0)) {
            release_heap(replace(editor, cleared));
            let fresh = array_span(editor);
            if (usize(0) < len(fresh)) {
                let divisor = read(element(fresh, usize(0)));
                u32(42) / divisor
            } else { u32(0) }
        } else {
            release_heap(cleared);
            u32(0)
        }
    """)
    fault = attempt(typed_pick(1, 2), "release_heap(current);\nbreak u32(0);", "cleared",
                    f"let value = {operation};\nrelease_heap(current);\nbreak value;")
    first = put_first("current", "u32(7)") + ";\ncontinue(current, remaining - usize(1));"
    return source(start(typed_pick(3, 4), 9601,
                        delay_fault(fault, first)))


def n07():
    lost = attempt(typed_pick(3, 5), "release_heap(current);\nbreak u32(0);", "replacement",
                   "continue(replacement, true);")
    repeat = loop("current = seed, later = false", on(
        "later", "release_heap(current);\nbreak u32(0);", lost))
    return source(start(typed_pick(1, 2), 9701, repeat))


def n08():
    bad = "release_heap(second);\ncontinue(first, first, true);"
    done = "release_heap(second);\nrelease_heap(first);\nbreak u32(0);"
    repeat = loop("first = seed, second = spare, later = false", on("later", done, bad))
    initial = attempt(typed_pick(2, 3), "release_heap(seed);\nu32(9802)", "spare", repeat)
    return source(start(typed_pick(1, 4), 9801, initial))


class ReleaseTrace:
    def __init__(self, fail_at):
        self.fail_at = fail_at
        self.attempts = []
        self.live = set()
        self.releases = []

    def allocate(self, capacity):
        if capacity == 0:
            return (None, [])
        self.attempts.append(capacity)
        key = len(self.attempts)
        if key == self.fail_at:
            return None
        self.live.add(key)
        return key, [0] * capacity

    def release(self, owner):
        key, elements = owner
        if key is None:
            assert not elements
        else:
            self.live.remove(key)
            self.releases.append(key)


def expected_observation(number, flag, failure_index):
    trace = ReleaseTrace(failure_index)
    initial = {
        1: (1, 2), 2: (1, 2), 3: (1, 2), 4: (1, 2),
        5: (3, 4), 6: (2, 3), 7: (1, 2), 8: (2, 4),
    }
    initial_status = 8000 + number * 100
    current = trace.allocate(initial[number][int(flag)])
    if current is None:
        value = initial_status + 1
    elif number == 1:
        value = (3 if flag else 2) * 7
        trace.release(current)
    elif number == 2:
        value = 47
        for size, token in ([(5, 83), (3, 89)] if flag else [(3, 89)]):
            next_owner = trace.allocate(size)
            if next_owner is not None:
                trace.release(current)
                current = next_owner
                value = token
        trace.release(current)
    elif number in (3, 4):
        if number == 3:
            appends = (4 if flag else 3)
            increment, normal_payload, final_payload = 1, 12, 37
        else:
            appends = (5 if flag else 4)
            increment, normal_payload, final_payload = 2, 17, 53
        filled = 0
        for step in range(appends):
            backing = current[1]
            if filled == len(backing):
                expanded = trace.allocate(len(backing) + increment)
                if expanded is None:
                    continue
                expanded[1][:len(backing)] = backing
                trace.release(current)
                current = expanded
                backing = expanded[1]
            backing[filled] = final_payload if step + 1 == appends else normal_payload
            filled += 1
        values = current[1]
        value = 1000 * filled + 64 * values[0] + values[filled - 1]
        trace.release(current)
    elif number == 5:
        replacement = trace.allocate(0 if flag else 1)
        if replacement is None:
            value = 51
        else:
            trace.release(current)
            current = replacement
            value = 0 if flag else 65
        trace.release(current)
    elif number == 6:
        right = trace.allocate(2 if flag else 1)
        if right is None:
            trace.release(current)
            value = 8602
        else:
            replacement = trace.allocate(6 if flag else 4)
            if replacement is not None:
                trace.release(right)
                right = replacement
                value = 67
            else:
                value = 61
            trace.release(right)
            trace.release(current)
    elif number == 7:
        value = 71
        for size in ([3] if flag else [5, 3]):
            replacement = trace.allocate(size)
            if replacement is None:
                break
            trace.release(current)
            current = replacement
            value = 79
        trace.release(current)
    else:
        value = 103 if flag else 101
        trace.release(current)
    assert not trace.live
    return {
        "flag": flag,
        "fail_at": failure_index,
        "value": value,
        "allocation_attempts": len(trace.attempts),
        "attempt_lengths": trace.attempts,
        "free": trace.releases,
    }


def outcomes(number):
    rows = []
    for flag in (False, True):
        normal = expected_observation(number, flag, 0)
        rows.append(normal)
        for rank in range(1, normal["allocation_attempts"] + 1):
            row = expected_observation(number, flag, rank)
            assert row["allocation_attempts"] >= rank
            assert row["attempt_lengths"][:rank] == normal["attempt_lengths"][:rank]
            assert sorted(row["free"]) == [i for i in range(1, row["allocation_attempts"] + 1) if i != rank]
            rows.append(row)
        assert sorted(normal["free"]) == list(range(1, normal["allocation_attempts"] + 1))
    return rows


POSITIVE = (
    (p01, (LOCAL, CONTROL), NUMERIC,
     "同じ array を反復して運び、毎周書き足した先頭の値を break で受け取った後に読む。"),
    (p02, (CHANGE, KEEPS, CONTROL, PAIR), NUMERIC + ("18.1–18.8",),
     "配列本体を貸して持ち主を入れ替え、古い配列をすぐ終える。失敗なら元の内容を保って次の周に進む。"),
    (p03, (CHANGE, KEEPS, CARRIER, CONTROL, PAIR, GROW), PRODUCT + NUMERIC + ("25.6a", "25.7–25.8"),
     "使用長を積の数値 field に保持。満杯時に一要素分広げ、全範囲のコピーを閉じてから field を入れ替え、追加する。"),
    (p04, (CHANGE, KEEPS, CONTROL, GROW), NUMERIC + ("25.6a", "25.7–25.8"),
     "別の持ち主へ内容を写し、古い配列を終え、新しい値を次の周に渡す。失敗時は古い値と内容を保つ。"),
    (p05, (CHANGE, KEEPS, CONTROL), NUMERIC,
     "正の長さの持ち主を、実行時に長さ零または一の配列に入れ替える。零の確保と解放は標準確保器を呼ばない。"),
    (p06, (CHANGE, KEEPS, CARRIER, CONTROL), PRODUCT + NUMERIC,
     "二つの配列と数値を積に運び、右だけを入れ替える。左の実内容を照合し、break で返した積を右、左の順に解放。"),
    (p07, (CHANGE, CONTROL), NUMERIC + ("27.9",),
     "置換の成功で新しい持ち主を値渡しする。実行時の選択による早い return と通常 break の全出口で解放する。"),
    (p08, (LOCAL, CARRIER, CONTROL), PRODUCT + NUMERIC,
     "同じ配列と最新の数値を積で運ぶ。二つの continue のどちらでも array の責務を保存し、break 後に内容を照合する。"),
)

NEGATIVE = (
    (n01, "stale_length_bounds", True, ("5.2", "13.5a", "25.6"),
     "後の周に、新しい短い配列の要素を旧配列の長さで正当化する。",
     "新しい span の境界に対する添字の証明がない。古い長さは新しい owner を証明しない。"),
    (n02, "borrow_crosses_replace", True, ("13.5a–13.5b", "25.4–25.5"),
     "後の周で、あとで使う旧 span を残して同じ place の持ち主を入れ替える。",
     "入替えが実行される時点で旧領域に依存する span が生きている。"),
    (n03, "owner_leak", True, ("4.3", "18.8", "27.7"),
     "後の周の一方の break で生きた owner の責務を残す。",
     "break が終える scope に non-Discardable の責務を残す。"),
    (n04, "double_release", True, ("4.2–4.7", "27.2"),
     "後の周で同じ owner を二回 release_heap に渡す。",
     "二回目は既に消費済みの束縛を使う。"),
    (n05, "use_after_move", True, ("4.2–4.7", "18.2", "18.6", "27.2"),
     "後の周で消費する関数に渡した元の束縛を、再び貸そうとする。",
     "値渡しで消費された元の束縛を参照しようとする。"),
    (n06, "stale_element_fact", True, ("5.4", "8.1", "13.5a", "17.4", "34.7"),
     "後の周で旧配列の非ゼロの要素を見た後、ゼロ初期化された別の配列の要素を除数にする。",
     "入替え後の要素の値に非ゼロの証明がなく、除算の前提を満たさない。"),
    (n07, "owner_leak", False, ("4.3", "27.6"),
     "確保成功の continue は fresh だけを運び、それまでの owner を解放も移転もしない。",
     "後退辺で終了する現在周の non-Discardable の責務を置き去りにする。"),
    (n08, "duplicate_loop_transfer", False, ("4.7", "27.2", "27.6"),
     "片方の owner を終えた後、一つの元の責務を二つの loop parameter に重複して渡す。",
     "左から右への引数評価で、二番目の値使用が先に消費された owner に到達する。"),
)


def write_programs():
    ORIGINALS.mkdir(mode=0o700)
    rows = []
    for i, (render, axes, sections, reason) in enumerate(POSITIVE, 1):
        identifier = f"T2P{i:02}"
        if PAIR in axes:
            programs = {"direct": render(False), "split": render(True)}
        else:
            programs = {"direct": render()}
        for form, program in programs.items():
            (ORIGINALS / f"{identifier}-{form}.nl").write_text(program)
        rows.append({"identifier": identifier, "expected": "accept", "features": axes,
                     "forms": list(programs), "sections": COMMON + sections, "reason": reason, "outcomes": outcomes(i)})
    for i, (render, fault, later_only, sections, reason, expected_diagnostic) in enumerate(NEGATIVE, 1):
        identifier = f"T2N{i:02}"
        (ORIGINALS / f"{identifier}-direct.nl").write_text(render())
        rows.append({"identifier": identifier, "expected": "reject", "fault": fault,
                     "late_only": later_only, "forms": ["direct"], "sections": COMMON + sections,
                     "reason": reason, "expected_diagnostic": expected_diagnostic, "outcomes": []})
    counts = Counter(axis for row in rows if row["expected"] == "accept" for axis in row["features"])
    faults = Counter(row["fault"] for row in rows if row["expected"] == "reject")
    late = sum(row.get("late_only", False) for row in rows)
    assert len(POSITIVE) == len(NEGATIVE) == 8
    assert all(counts[axis] >= threshold for axis, threshold in
               [(LOCAL, 1), (CHANGE, 3), (KEEPS, 2), (CARRIER, 2), (CONTROL, 3), (PAIR, 2), (GROW, 2)])
    assert len(faults) >= 5 and late >= 3
    payload = {
        "topic": 2,
        "spec": "755ffe8b74492e5d4f9afc084d890b9df144df9f",
        "amendment": "https://github.com/wakairo/NewLang_Compiler/issues/2686#issuecomment-8298012519",
        "baseline_measurement_required": False,
        "allocation_observation": "One-based standard allocator attempts. A zero-length array has no attempt or free event.",
        "fault_kinds": faults, "positive_axes": counts, "late_only_negatives": late, "cases": rows,
    }
    (ORIGINALS / "oracle.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    write_programs()
