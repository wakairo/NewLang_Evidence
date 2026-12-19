from pathlib import Path
from textwrap import dedent

def freeze(name, source):
    data = dedent(source).lstrip().encode()
    path = Path(name + ".nl")
    if path.exists():
        assert path.read_bytes() == data
    else:
        path.write_bytes(data)

freeze("plain-local-array", """
    fn value() -> u8 {
        let values = Array<u8,1>{u8(57)};
        u8(39)
    }
    fn main() -> unit {
        let got = value();
        assert(got == u8(39));
        unit
    }
""")
freeze("plain-formal-array", """
    fn value(values: Array<u8,1>) -> u8 {
        u8(39)
    }
    fn main() -> unit {
        let values = Array<u8,1>{u8(57)};
        let got = value(values);
        assert(got == u8(39));
        unit
    }
""")
freeze("formal-array-match", """
    sum Signal { Keep(u8), Empty }
    fn value(values: Array<Signal,1>) -> u8 {
        loan_read(values) { |root|
            let window = array_span(root);
            let child = read(element(window, usize(0)));
            match child { Keep(v) => { v }, Empty => { u8(39) } }
        }
    }
    fn main() -> unit {
        let values = Array<Signal,1>{Signal::Keep(u8(57))};
        let got = value(values);
        assert(got == u8(57));
        unit
    }
""")
freeze("local-array-match", """
    sum Signal { Keep(u8), Empty }
    fn value() -> u8 {
        let values = Array<Signal,1>{Signal::Keep(u8(57))};
        loan_read(values) { |root|
            let window = array_span(root);
            let child = read(element(window, usize(0)));
            match child { Keep(v) => { v }, Empty => { u8(39) } }
        }
    }
    fn main() -> unit {
        let got = value();
        assert(got == u8(57));
        unit
    }
""")
SCAN = """
    fn scan(data: Array<Option<u8>,2>, start: usize) -> u8 {
        loop (offset = start) {
            let classified = loan_read(data) { |root|
                let view = array_span(root);
                if (offset < len(view)) {
                    match read(element(view, offset)) {
                        Some(payload) => { Option<u8>::Some(payload) },
                        None => { Option<u8>::None },
                    }
                } else { Option<u8>::None }
            };
            let byte = match classified {
                Some(payload) => { payload },
                None => { u8(0) },
            };
            if (offset < usize(2)) {
                if (byte == u8(0)) { continue(offset + usize(1)); } else { break byte; }
            } else { break u8(211); }
        }
    }

    fn main() -> unit {
        let data = Array<Option<u8>,2>{Option<u8>::None, Option<u8>::Some(u8(73))};
        let present = scan(data, usize(0));
        let short = scan(data, usize(2));
        assert(present == u8(73));
        assert(short == u8(211));
        unit
    }
"""
freeze("postloan-match-in-loop", SCAN)
freeze("postloan-copy-in-loop", SCAN.replace("Option<u8>::Some(payload)", "payload").replace(
    "None => { Option<u8>::None },", "None => { u8(0) },").replace(
    "} else { Option<u8>::None }", "} else { u8(0) }").replace(
    """let byte = match classified {
                Some(payload) => { payload },
                None => { u8(0) },
            };""", "let byte = classified;"))
ARM = """
    fn scan(data: Array<Option<u8>,2>, start: usize) -> u8 {
        loan_read(data) { |original|
            let window = array_span(original);
            let limit = len(window);
            loop (cursor = start) {
                if (cursor < limit) {
                    let current = read(element(window, cursor));
                    let value = match current {
                        Some(payload) => { payload },
                        None => { u8(0) },
                    };
                    if (value == u8(0)) { continue(cursor + usize(1)); } else { break value; }
                } else { break u8(211); }
            }
        }
    }

    fn main() -> unit {
        let data = Array<Option<u8>,2>{Option<u8>::None, Option<u8>::Some(u8(73))};
        let present = scan(data, usize(0));
        let short = scan(data, usize(2));
        assert(present == u8(73));
        assert(short == u8(211));
        unit
    }
"""
freeze("normal-arms", ARM)
freeze("break-arm", ARM.replace("Some(payload) => { payload },", "Some(payload) => { break payload; },"))
freeze("continue-arm", ARM.replace("None => { u8(0) },", "None => { continue(cursor + usize(1)); },"))
freeze("two-slots", ARM.replace("loop (cursor = start)", "loop (cursor = start, memo = u8(5))").replace("continue(cursor + usize(1))", "continue(cursor + usize(1), memo)").replace("break u8(211)", "break (memo + u8(206))"))
freeze("two-usize-slots", ARM.replace("loop (cursor = start)", "loop (cursor = start, prior = start)").replace("continue(cursor + usize(1))", "continue(cursor + usize(1), cursor)").replace("if (value == u8(0))", "if (value == u8(0) && prior <= cursor)"))
PLAIN = Path("plain-local-array.nl").read_text()
freeze("plain-local-array-unreached", PLAIN.replace("let got = value();", "let got = u8(39);"))
freeze("plain-local-array-with-formal", PLAIN.replace("fn value()", "fn value(x: u8)").replace("let got = value();", "let got = value(u8(39));").replace("    u8(39)\n", "    x\n"))
freeze("plain-local-array-in-main", """
    fn main() -> unit {
        let values = Array<u8,1>{u8(57)};
        let got = u8(39);
        assert(got == u8(39));
        unit
    }
""")
freeze("plain-local-array-usize", PLAIN.replace("-> u8", "-> usize").replace("u8(39)", "usize(39)"))
freeze("plain-local-array-unit", """
    fn prepare() -> unit {
        let values = Array<u8,1>{u8(57)};
        unit
    }
    fn main() -> unit {
        prepare();
        unit
    }
""")
freeze("plain-local-array-unit-with-formal", """
    fn prepare(x: usize) -> unit {
        let values = Array<u8,1>{u8(57)};
        assert(x == usize(39));
        unit
    }
    fn main() -> unit {
        prepare(usize(39));
        unit
    }
""")
freeze("plain-local-array-result", """
    fn prepare() -> Array<u8,1> {
        let values = Array<u8,1>{u8(57)};
        values
    }
    fn main() -> unit {
        let values = prepare();
        let got = loan_read(values) { |root| read(element(array_span(root), usize(0))) };
        assert(got == u8(57));
        unit
    }
""")
freeze("plain-local-array-direct-tail", """
    fn value() -> Array<u8,1> {
        Array<u8,1>{u8(57)}
    }
    fn main() -> unit {
        let values = value();
        let got = loan_read(values) { |root| read(element(array_span(root), usize(0))) };
        assert(got == u8(57));
        unit
    }
""")
freeze("plain-local-product", """
    struct Record { a: u8 }
    fn value() -> u8 {
        let values = Record{a: u8(57)};
        u8(39)
    }
    fn main() -> unit {
        let got = value();
        assert(got == u8(39));
        unit
    }
""")
freeze("plain-local-array-two-u8", PLAIN.replace("Array<u8,1>{u8(57)}", "Array<u8,2>{u8(57), u8(61)}"))
freeze("plain-local-array-three-u8", PLAIN.replace("Array<u8,1>{u8(57)}", "Array<u8,3>{u8(57), u8(61), u8(29)}"))
freeze("plain-local-array-two-usize", PLAIN.replace("Array<u8,1>{u8(57)}", "Array<usize,2>{usize(57), usize(61)}"))
freeze("plain-local-array-two-option", PLAIN.replace("Array<u8,1>{u8(57)}", "Array<Option<u8>,2>{Option<u8>::Some(u8(57)), Option<u8>::None}"))
freeze("two-mixed-scalar-slots", ARM.replace("loop (cursor = start)", "loop (cursor = start, memo = u8(211))").replace("continue(cursor + usize(1))", "continue(cursor + usize(1), memo)").replace("break u8(211)", "break memo"))
freeze("read-result-then-match-in-loop", SCAN.replace("""match read(element(view, offset)) {
                        Some(payload) => { Option<u8>::Some(payload) },
                        None => { Option<u8>::None },
                    }""", "read(element(view, offset))"))
freeze("read-result-then-match-no-loop", """
    fn scan(data: Array<Option<u8>,2>, start: usize) -> u8 {
        let classified = loan_read(data) { |root|
            let view = array_span(root);
            if (start < len(view)) { read(element(view, start)) } else { Option<u8>::None }
        };
        match classified { Some(payload) => { payload }, None => { u8(211) } }
    }

    fn main() -> unit {
        let data = Array<Option<u8>,2>{Option<u8>::None, Option<u8>::Some(u8(73))};
        let present = scan(data, usize(1));
        let short = scan(data, usize(2));
        assert(present == u8(73));
        assert(short == u8(211));
        unit
    }
""")
freeze("postloan-match-no-loop-guarded-payload", """
    fn scan(data: Array<Option<u8>,2>, start: usize) -> usize {
        let classified = loan_read(data) { |root|
            let view = array_span(root);
            if (start < len(view)) {
                match read(element(view, start)) {
                    Some(payload) => { Option<usize>::Some(usize(payload)) },
                    None => { Option<usize>::None },
                }
            } else { Option<usize>::None }
        };
        match classified { Some(payload) => { payload }, None => { start } }
    }
    fn main() -> unit {
        let data = Array<Option<u8>,2>{Option<u8>::None, Option<u8>::Some(u8(73))};
        let present = scan(data, usize(1));
        let short = scan(data, usize(2));
        assert(present == usize(73));
        assert(short == usize(2));
        unit
    }
""")
freeze("postloan-return-arm", SCAN.replace("""let byte = match classified {
                Some(payload) => { payload },""", """let byte = match classified {
                Some(payload) => { return payload; },"""))
freeze("postloan-break-arm", SCAN.replace("""let byte = match classified {
                Some(payload) => { payload },""", """let byte = match classified {
                Some(payload) => { break payload; },"""))
freeze("postloan-bound-other-index", SCAN.replace("element(view, offset)", "element(view, start)"))
freeze("postloan-mixed-mode", SCAN.replace("loan_read(data)", "loan_write(data)"))
freeze("nested-loop-under-one-read-loan", ARM.replace(
    """let value = match current {
                        Some(payload) => { payload },
                        None => { u8(0) },
                    };""", """let value = loop (inner = usize(0)) {
                        let output = match current {
                            Some(payload) => { payload },
                            None => { u8(0) },
                        };
                        break output;
                    };"""))
freeze("loop-detached-ordinary-formal", """
    sum Packet { Included(u8), Empty }
    fn select(packet: Packet, offset: usize, default: u8) -> u8 {
        loop (cursor = offset, fallback = default) {
            let current = if (cursor < usize(1)) { Packet::Empty } else { packet };
            let repack = current;
            let byte = match repack { Included(v) => { v }, Empty => { fallback } };
            if (cursor < usize(1)) {
                continue(cursor + usize(1), u8(211));
            } else { break byte; }
        }
    }

    fn main() -> unit {
        let present = select(Packet::Included(u8(73)), usize(0), u8(52));
        let short = select(Packet::Empty, usize(0), u8(52));
        assert(present == u8(73));
        assert(short == u8(211));
        unit
    }
""")
freeze("postloan-match-registered-only", SCAN[:SCAN.index("    fn main()")].rstrip() + "\nfn main() -> unit { unit }\n")
