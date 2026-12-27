# (kind, right text, wrong text, the line with the wrong place: a part of the wrong text or of
#  a line that stays, what is missing or wrong[, lines that fall because of the same error])
P=[]
def prog(name,base,*e): P.append((name,base,e))
prog('calendar-1','calendar',
 ('form',"{ year % i32(400) } == i32(0)","year % i32(400) == i32(0)","year % i32(400)","two operators in one expression"),
 ('type',"let shifted = { number % i32(7) } + i32(3);","let shifted = { number % i32(7) } + 3;","+ 3;","a number without its type"),
 ('name',"let last = loop (d = first, left = days)","let last = loop (d = start, left = days)","d = start","start is not defined; first is meant"))
prog('calendar-2','calendar',
 ('proof',"    if (year < i32(1) || year > i32(9999) || month","    if (month","{ year - i32(1) }","year is not known to be small: year >= 1 and year <= 9999",["y * i32(365)","{ whole + {"]),
 ('proof',"    if (d@year < i32(9999)) { Date { year: d@year + i32(1), month: i32(1), day: i32(1) } } else { d }","    Date { year: d@year + i32(1), month: i32(1), day: i32(1) }","d@year + i32(1), month: i32(1)","d@year < 2147483647"),
 ('type',"        None => { i32(-2147483648) },","        None => { i64(-2147483648) },","i64(-2147483648)","the arms have different types, i64 and i32",["Some(n) => {"]))
prog('calendar-3','calendar',
 ('form',"    } else {\n        if (month == i32(4)","    } else if (month == i32(99)) { i32(0) } else {\n        if (month == i32(4)","else if","else if; write else { if .. }"),
 ('type',"store(weekday_out, weekday(n));","store(weekday_out, u8(1));","store(weekday_out","u8 where the place holds i32"),
 ('name',"month: d@month + i32(1)","month: d.month + i32(1)","d.month","a field is read with @"),
 ('form',"{ year % i32(100) } == i32(0)","year % i32(100) == i32(0)","year % i32(100)","two operators in one expression"),
 ('arity',"Date { year: year, month: month, day: day }","Date { year: year, month: month }","Date { year: year, month: month }","the field day is missing"))
prog('groups-1','groups',
 ('proof',"if (p == i || p >= len(parent)) { return i; }","if (p == i) { return i; }","element(parent, p)","p < len(parent)"),
 ('proof',"    if (large > usize(4294967295)) { return false; } else { unit };\n","","u32(large)","large <= 4294967295"),
 ('proof',"        if ({ len(edges) - e } < usize(2)) { return Option<usize>::None; } else { unit };\n","","element(edges, e + usize(1))","e + 1 < len(edges)"),
 ('proof',"            assert(groups > usize(0));\n","","groups - usize(1)","groups > 0"))
prog('groups-2','groups',
 ('owner',"                    release_heap(sizes);\n                    release_heap(parents);\n","                    release_heap(sizes);\n","                    release_heap(sizes);","parents is not released",["Some(parents) => {","match try_heap_array<u32>(len(labels)) {","        },\n    }\n}"]),
 ('owner',"None => { release_heap(parents); i64(-2) },","None => { i64(-2) },","None => { i64(-2) },\n                Some(sizes)","parents is not released when the second array is refused",["match try_heap_array<u32>(len(labels)) {"]),
 ('proof',"i < usize(4294967295)) { store(f","true) { store(f","u32(i) + u32(1)","u32(i) + 1 fits: i < 4294967295"),
 ('type',"let sy = read(element(size, y));","let sy = element(size, y);","let sy","a ref where the number is meant: read(..) is missing",["let free = ","store(element(size, large), sx + sy);","let small","let large"]))
prog('groups-3','groups',
 ('form',"            continue(i + usize(1));\n        } else { return unit; }","            i + usize(1)\n        } else { return unit; }","            i + usize(1)\n","the body of a loop ends without continue",["loop (i = usize(0)) {\n        if (i < len(s))"]),
 ('name',"let y = root(parent, b);","let y = find_root(parent, b);","find_root","no function of this name; root is meant"),
 ('form',"        } else { continue(e + usize(2), groups); }","        } else { continue(e + usize(2), groups) }","continue(e + usize(2), groups) }","; is missing after continue"),
 ('type',"        Some(n) => { if (n <= usize(4294967295)) { i64(n) } else { i64(-1) } },","        Some(n) => { if (n <= usize(4294967295)) { n } else { i64(-1) } },","{ n } else","usize where i64 is meant: i64(n)"),
 ('proof',"i >= len(labels) || i > usize(4294967295)","i > usize(4294967295)","store(element(labels, i)","i < len(labels)"))
prog('intervals-1','intervals',
 ('proof',"    if (k < { len(ends) / usize(2) }) {\n        let i = k * usize(2);\n        Interval","    if (k < len(ends)) {\n        let i = k * usize(2);\n        Interval","Interval { from: read(element(ends, i))","2 k + 1 < len(ends): k < len(ends) / 2",["let i = k * usize(2);\n        Interval"]),
 ('proof',"        if (i >= count) { return unit; } else { unit };","        if (i == count) { return unit; } else { unit };","continue(i + usize(1));","i + 1 fits: i < count; i != count does not say it"))
prog('intervals-2','intervals',
 ('form',"{ len(ends) % usize(2) } != usize(0)","len(ends) % usize(2) != usize(0)","len(ends) % usize(2)","two operators in one expression"),
 ('form',"if (x@from < y@from) { j } else { best }","x@from < y@from ? j : best","? j","there is no ? :"),
 ('type',"fn joins(a: Interval, b: Interval) -> bool {","fn joins(a: Interval, b: Interval) -> Bool {","-> Bool","no type of this name; bool is meant"),
 ('type',"    if (count == usize(0)) { return Option<usize>::Some(usize(0)); }","    if (count == usize(0)) { return usize(0); }","return usize(0)","usize where Option<usize> is promised"),
 ('proof',"if (n <= usize(9223372036854775807)) { i64(n) } else { i64(-1) }","i64(n)","i64(n)","n <= 9223372036854775807"),
 ('arity',"    exchange(ends, i, first_from","    exchange(i, first_from","exchange(i","the argument ends is missing"))
prog('json-1','json',
 ('proof',"    if (depth < len(stack)) {\n        store(element(stack, depth), match","    if (true) {\n        store(element(stack, depth), match","store(element(stack, depth)","depth < len(stack)"),
 ('proof',"    if (whole <= first) {","    if (whole == first) {","{ whole - first }","first <= whole; whole != first does not say it"),
 ('proof',"depth == usize(0) || depth > len(stack)","depth > len(stack)","depth - usize(1))) }","depth > 0"),
 ('form',"    let after_e = after_fraction + usize(1);\n    let sign = peek(s, after_e);","    let sign = peek(s, after_fraction + usize(1));\n    let after_e = after_fraction + usize(1) + usize(0);","+ usize(0)","two operators in one expression"),
 ('type',"            if (output@full) { code_of(Problem::NoRoom) } else { i32(0) }","            if (output@full) { Problem::NoRoom } else { i32(0) }","{ Problem::NoRoom }","Problem where i32 is meant: code_of(..)"))
prog('json-2','json',
 ('form',"        BadString => { i32(4) },\n","","match p {","the arm BadString is missing"),
 ('name',"sum Open { List, Object }","sum Opening { List, Object }","sum Opening","the name of the type is Open where it is used",["fn push(","let what = "]),
 ('type',"    if (is_digit(c)) { return true; } else { unit };\n    if (c >= u8(97)","    if (is_digit(c) == true) { return true; } else { unit };\n    if (c >= u8(97)","is_digit(c) == true","== is not defined for bool"),
 ('form',"            put_part(to, o, s, at, end);","            put_part(to, o, s, at, end)","put_part(to, o, s, at, end)","; is missing"),
 ('proof',"    if (used < len(to)) {\n        store(element(to, used), c);","    if (used <= len(to)) {\n        store(element(to, used), c);","store(element(to, used), c)","used < len(to)"),
 ('type',"word_end(s, from, array_span(r)) }; } else { unit };\n    if (c == u8(102))","word_end(s, from, r) }; } else { unit };\n    if (c == u8(102))","word_end(s, from, r)","a ref to an array where a span is meant: array_span(r)"))
prog('matrix-1','matrix',
 ('proof',"modulus == u64(0) || modulus > u64(2147483647)) { return u64(0)","modulus > u64(2147483647)) { return u64(0)","let x = at(a, row, k) % modulus;","modulus != 0",["let y = at(b, k, column) % modulus;","let product = { x * y } % modulus;\n        continue(k","continue(k + usize(1), { { sum"]),
 ('proof'," || row > usize(1000) || side > usize(1000)) { return u64(0)"," || side > usize(1000)) { return u64(0)","let i = { row * side } + column;\n    if (i < len(cells)) { read","row * side fits: row <= 1000"),
 ('owner',"        None => { end_square(base); end_square(result); return failed; },","        None => { end_square(base); return failed; },","None => { end_square(base); return failed; },\n        Some(m) => { m },\n    };\n    let answer","result is not released"),
 ('proof',"side == usize(0) || side != len(start)","side != len(start)","let last = side - usize(1);","side > 0",["let factor = "]))
prog('matrix-2','matrix',
 ('form',"        if ({ left % u64(2) } == u64(1)) {","        if (left % u64(2) == u64(1)) {","left % u64(2) ==","two operators in one expression"),
 ('type',"            set(result, i, i, u64(1) % modulus);","            set(result, i, i, 1 % modulus);","1 % modulus","a number without its type"),
 ('form',"        } else { unit };\n        multiply(spare, base, base, modulus);","        }\n        multiply(spare, base, base, modulus);","        }\n        multiply(spare, base, base","else is missing"),
 ('owner',"fn end_square(m: Square) -> unit {\n    let Square { cells, side } = m;\n    release_heap(cells)","fn end_square(m: Square) -> unit {\n    release_heap(m@cells)","release_heap(m@cells)","an owner is not taken out of a field: let Square { cells, side } = m;"),
 ('type',"copy_square(result, spare);","copy_square(spare@cells, result);","copy_square(spare@cells","the ref of a field where the ref of the matrix is meant"))
prog('maze-1','maze',
 ('proof',"width == usize(0) || cell >= len(maze)","cell >= len(maze)","cell % width","width != 0",["column < { width"]),
 ('proof',"        if (step@distance == u32(4294967295)) { return Option<u32>::None; } else { unit };\n","","step@distance + u32(1)","step@distance < 4294967295"),
 ('proof',"head >= read(s@tail) || head >= len(queue)","head >= read(s@tail)","Option<Step>::Some(read(element(queue, head)))","head < len(queue)"))
prog('maze-2','maze',
 ('type',"seen: HeapArray<bool>","seen: HeapArray<u8>","seen: HeapArray<u8>","the field holds HeapArray<bool>",["Search { seen: seen, queue","if (read(element(seen, cell)))","store(element(seen, cell), true)"]),
 ('name',"struct Step { cell: usize, distance: u32 }","struct Step { cell: usize, steps: u32 }","steps: u32","the field is called distance where it is used",["Step { cell: cell, distance","Option<u32>::Some(step@distance)","if (step@distance ==","let distance = "]),
 ('form',"        None => { i64(-3) },\n        Some(s) => {","        None => { i64(-3) }\n        Some(s) => {","None => { i64(-3) }\n","a comma is missing between the arms"))
prog('shares-1','shares',
 ('alias',"    store(from@parts, u64(0));\n    let parts = read(to@parts);\n    if (parts == u64(0)) { return Move::NoParts; } else { unit };\n    let each = have / parts;","    let parts = read(to@parts);\n    if (parts == u64(0)) { return Move::NoParts; } else { unit };\n    store(from@parts, u64(0));\n    let each = have / read(to@parts);","have / read(to@parts)","from and to can be the same account; read(to@parts) != 0 is not known after the store",["share(element(accounts, a), element(accounts, b))"]),
 ('proof',"    if (amount > have) { return Move::TooMuch; } else { unit };\n","","have - amount","amount <= have"),
 ('type',"moves + u64(read(a@moves))","moves + read(a@moves)","moves + read(a@moves)","u32 and u64: u64(..)"),
 ('proof',"        if ({ len(orders) - i } < usize(3)) { return refused; } else { unit };\n","","subspan(orders, i, usize(3))","3 <= len(orders) - i"))
prog('shares-2','shares',
 ('proof',"    if (a >= len(accounts) || b >= len(accounts))","    if (a >= len(accounts))","element(accounts, a), element(accounts, b), n)","b < len(accounts)",["share(element(accounts, a), element(accounts, b))"]),
 ('proof',"if (n < u32(4294967295)) { store(a@moves, n + u32(1)); } else { unit }","store(a@moves, n + u32(1))","store(a@moves, n + u32(1))","n < 4294967295"),
 ('form',"Done(_) => { false }, TooMuch => { true }, NoParts => { true },","Done(_) => { false }, _ => { true },","_ => { true }","_ is no arm; all variants are written"))
