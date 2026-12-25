import re
M="fn main() -> unit {\n%s\n    unit\n}\n"
def w(n,s): open(n+".nl","w").write(s)
def arr(name,vals,t="u8"): return "    let %s = Array<%s,%d>{%s};\n"%(name,t,len(vals),", ".join("%s(%d)"%(t,v) for v in vals))
# ---- 69
f69='''fn lower(c: u8) -> u8 {
    if (c >= u8(65)) { if (c <= u8(90)) { c + u8(32) } else { c } } else { c }
}
fn starts_no(s: span<read,u8>) -> bool {
    if (len(s) >= usize(2)) {
        if (read(element(s, usize(0))) == u8(110)) { read(element(s, usize(1))) == u8(111) } else { false }
    } else { false }
}
// The item at the start of s is t: same letters, then the end or a comma.
fn item_is(s: span<read,u8>, t: span<read,u8>) -> bool {
    loop (i = usize(0)) {
        if (i < len(s)) {
            let a = read(element(s, i));
            if (i < len(t)) {
                let b = read(element(t, i));
                if (lower(a) == lower(b)) { continue(i + usize(1)); } else { return false; }
            } else { return a == u8(44); }
        } else { return i == len(t); }
    }
}
fn next_item(s: span<read,u8>, from: usize) -> Option<usize> {
    loop (i = from) {
        if (i < len(s)) {
            if (read(element(s, i)) == u8(44)) { break Option<usize>::Some(i + usize(1)); } else { continue(i + usize(1)); }
        } else { break Option<usize>::None; }
    }
}
// What the item at p says about t: 0 nothing, 1 it is t, 2 it is "no" and t.
fn item_at(all: span<read,u8>, p: usize, t: span<read,u8>) -> u8 {
    if (p > len(all)) { return u8(0); } else { unit };
    let rest = subspan(all, p, len(all) - p);
    if (item_is(rest, t)) { return u8(1); } else { unit };
    if (len(rest) < usize(2)) { return u8(0); } else { unit };
    let named = subspan(rest, usize(2), len(rest) - usize(2));
    if (starts_no(rest)) { if (item_is(named, t)) { u8(2) } else { u8(0) } } else { u8(0) }
}
fn in_list(t: span<read,u8>, all: span<read,u8>) -> bool {
    let no = starts_no(all);
    let first = if (no) { usize(2) } else { usize(0) };
    loop (p = first) {
        let said = item_at(all, p, t);
        if (said == u8(2)) { return false; } else { unit };
        if (said == u8(1)) { return if (no) { false } else { true }; } else { unit };
        match next_item(all, p) { None => { return no; }, Some(q) => { continue(q); }, }
    }
}
'''
m69=M%(arr("a",[110,111])+"    let r = loan_read(a) { |x| match_fstype(Option<span<read,u8>>::Some(array_span(x)), Option<span<read,u8>>::Some(array_span(x))) };")
def f(tail): return f69+tail+m69
head='fn match_fstype(ty: Option<span<read,u8>>, pattern: Option<span<read,u8>>) -> bool {\n'
w("69.bad",f(head+'''    match pattern {
        None => { match ty { None => { true }, Some(t) => { false }, } },
        Some(all) => { in_list(ty, all) },
    }
}
'''))
w("69.ok",f(head+'''    match pattern {
        None => { match ty { None => { true }, Some(t) => { false }, } },
        Some(all) => {
            match ty {
                None => { in_list(subspan(all, usize(0), usize(0)), all) },
                Some(t) => { in_list(t, all) },
            }
        },
    }
}
'''))
w("69.esc1",f69+'fn match_fstype(t: span<read,u8>, pattern: Option<span<read,u8>>) -> bool {\n    match pattern { None => { false }, Some(all) => { in_list(t, all) }, }\n}\n'+m69.replace("match_fstype(Option<span<read,u8>>::Some(array_span(x))","match_fstype(array_span(x)"))
# ---- 35: parse_expiry_date's words. 0 other, 1 never/false, 2 all/now, 3 no value
f35='''fn is4(v: span<read,u8>, a: u8, b: u8, c: u8) -> bool {
    if (len(v) == usize(3)) {
        if (read(element(v, usize(0))) == a) {
            if (read(element(v, usize(1))) == b) { read(element(v, usize(2))) == c } else { false }
        } else { false }
    } else { false }
}
fn is5(v: span<read,u8>, a: u8, b: u8, c: u8, d: u8, e: u8) -> bool {
    if (len(v) == usize(5)) {
        if (read(element(v, usize(0))) == a) {
            if (read(element(v, usize(1))) == b) {
                if (read(element(v, usize(2))) == c) {
                    if (read(element(v, usize(3))) == d) { read(element(v, usize(4))) == e } else { false }
                } else { false }
            } else { false }
        } else { false }
    } else { false }
}
fn word(v: span<read,u8>) -> u8 {
    if (is5(v, u8(110), u8(101), u8(118), u8(101), u8(114))) { return u8(1); } else { unit };
    if (is5(v, u8(102), u8(97), u8(108), u8(115), u8(101))) { return u8(1); } else { unit };
    if (is4(v, u8(97), u8(108), u8(108))) { return u8(2); } else { unit };
    if (is4(v, u8(110), u8(111), u8(119))) { u8(2) } else { u8(0) }
}
'''.replace("is4","is3")
m35=M%(arr("a",[97,108,108])+"    let r = loan_read(a) { |x| value_kind(Option<span<read,u8>>::Some(array_span(x))) };")
w("35.bad",f35+"fn value_kind(value: Option<span<read,u8>>) -> u8 {\n    word(value)\n}\n"+m35)
w("35.ok",f35+"fn value_kind(value: Option<span<read,u8>>) -> u8 {\n    match value { None => { u8(3) }, Some(v) => { word(v) }, }\n}\n"+m35)
w("35.esc1",f35+"fn value_kind(value: span<read,u8>) -> u8 {\n    word(value)\n}\n"+m35.replace("Option<span<read,u8>>::Some(array_span(x))","array_span(x)"))
# ---- 53
s53='''struct Member { type_info: usize, i: usize, a: usize, b: i8, c: i8, ending: u8 }
struct Out { type_info: usize }
'''
def t53(sig,body,call): return s53+"fn tuple_get_item(members: %s, item: usize, out: ref<write,Out>) -> bool {\n%s}\n"%(sig,body)+M%('''    let m = Member { type_info: usize(0), i: usize(0), a: usize(0), b: i8(0), c: i8(0), ending: u8(0) };
    let ms = Array<Member,1>{m};
    let o = Out { type_info: usize(0) };
    let r = loan_read(ms) { |x| loan_write(o) { |y| tuple_get_item(%s, usize(0), y) } };'''%call)
S="span<read,Member>"; O="Option<span<read,Member>>"
use="    let m = read(element(members, item));\n    let Member { type_info, i, a, b, c, ending } = m;\n    store(out@type_info, type_info);\n    true\n"
w("53.bad",t53(S,"    if (item == len(members)) { return false; } else { unit };\n"+use,"array_span(x)"))
w("53.ok",t53(S,"    if (item >= len(members)) { return false; } else { unit };\n"+use,"array_span(x)"))
# ---- 133
def t133(ty,e): return "fn is_char(c: u32) -> bool {\n    c < %s\n}\n"%e+M%"    let r = is_char(u32(65));"
w("133.bad_mixed",t133(0,"u16(65534)")); w("133.bad",t133(0,"u32(u16(65534))")); w("133.ok",t133(0,"u32(4294967294)"))
# ---- 109
g='    if (std >= i32(-2147480048)) { std - i32(3600) } else { i32(-2147483648) }\n'
def t109(sig,b,c): return "fn dlt_offset(%s, std: i32) -> i32 {\n%s}\n"%(sig,b)+M%("    let r = dlt_offset(%s, i32(3600));"%c)
w("109.bad",t109("parsed: i32","    if (parsed != i32(0)) { return parsed; } else { unit };\n"+g,"i32(1)"))
w("109.bad_option",t109("parsed: Option<i32>","    if (parsed != i32(0)) { return parsed; } else { unit };\n"+g,"Option<i32>::Some(i32(1))"))
w("109.ok",t109("parsed: Option<i32>","    match parsed { Some(v) => { return v; }, None => { unit }, };\n"+g,"Option<i32>::Some(i32(1))"))
# ---- 71
def t71(ln): return '''struct Fold { last_width: usize }
// kind: 0 a character, 8 backspace, 9 tab, 13 return
fn adjust_column(s: ref<write,Fold>, column: usize, kind: u8, width: usize) -> usize {
    if (column > usize(9223372036854775807)) { return column; } else { unit };
    if (width > usize(2)) { return column; } else { unit };
    if (kind == u8(8)) {
        let w = read(s@last_width);
        return if (w < column) { column - w } else { usize(0) };
    } else { unit };
    if (kind == u8(13)) { return usize(0); } else { unit };
    if (kind == u8(9)) {
%s        let past = column %% usize(8);
        let step = usize(8) - past;
        return column + step;
    } else { unit };
    store(s@last_width, width);
    column + width
}
'''%ln+M%"    let s = Fold { last_width: usize(0) };\n    let r = loan_write(s) { |p| adjust_column(p, usize(0), u8(9), usize(0)) };"
w("71.bad",t71("")); w("71.ok",t71("        store(s@last_width, usize(1));\n"))
# ---- 31
def t31(x): return '''fn blanks(modes: bool, owners: bool, vertical: bool, context: bool, uwidth: u32, gwidth: u32, level: u32) -> u32 {
    if (uwidth > u32(1000000)) { return u32(0); } else { unit };
    if (gwidth > u32(1000000)) { return u32(0); } else { unit };
    if (level > u32(1000000)) { return u32(0); } else { unit };
    let a = if (modes) { u32(10) } else { u32(1) };
    let names = uwidth + gwidth;
    let own = if (owners) { names + u32(2) } else { u32(0) };
    let v = if (vertical) { u32(0) } else { u32(1) };
%s    let b = a + own;
    let c = b + v;
%s    let e = level * u32(2);
    %s
}
'''%x+M%"    let r = blanks(true, true, false, false, u32(4), u32(4), u32(1));"
w("31.bad",t31(("    let x = if (context) { u32(0) } else { u32(1) };\n","    let d = c + x;\n","d + e"))); w("31.ok",t31(("","","c + e")))
# ---- 61
def t61(b): return "fn has_data(size: usize) -> bool {\n    %s\n}\n"%b+M%"    let r = has_data(usize(1));"
w("61.bad",t61("assert(size != usize(0));\n    true")); w("61.ok",t61("size != usize(0)"))
# ---- 55
def t55(guard,close): return '''struct Function { getter: bool, setter: bool, index: u16 }
fn property_of(f: ref<read,Function>, properties: span<read,u32>) -> Option<u32> {
%s    let i = usize(read(f@index));
%s
}
'''%(guard,close)+M%(arr("p",[7,8],"u32")+"    let f = Function { getter: false, setter: false, index: u16(0) };\n    let r = loan_read(p) { |x| loan_read(f) { |y| property_of(y, array_span(x)) } };")
get="Option<u32>::Some(read(element(properties, i)))"; N="Option<u32>::None"
chk="    if (i < len(properties)) { %s } else { %s }"%(get,N)
gd="    let accessor = if (read(f@getter)) { true } else { read(f@setter) };\n    if (accessor) { unit } else { return %s; };\n"%N
w("55.bad","" or t55("","    "+get)); w("55.fix_min",t55("",chk)); w("55.ok",t55(gd,chk))
# ---- 87 (PR 2511)
def t87(b): return '''struct Color { range: u64, text: HeapArray<u8> }
fn copy_text(from: span<read,u8>, to: span<write,u8>) -> unit {
    loop (i = usize(0)) {
        if (i < len(from)) {
            if (i < len(to)) { store(element(to, i), read(element(from, i))); continue(i + usize(1)); } else { return unit; }
        } else { return unit; }
    }
}
%s'''%b+'''fn end_color(c: Color) -> unit { let Color { range, text } = c; release_heap(text) }
fn main() -> unit {
    match try_heap_array<u8>(usize(2)) {
        None => { unit },
        Some(b) => {
            let c = Color { range: u64(2), text: b };
MAIN
        },
    }
}
'''
w("87.ok",t87('''fn clone_text(c: ref<read,Color>) -> Option<HeapArray<u8>> {
    let from = array_span(c@text);
    match try_heap_array<u8>(len(from)) {
        None => { Option<HeapArray<u8>>::None },
        Some(fresh) => {
            loan_write(fresh) { |w| copy_text(from, array_span(w)) };
            Option<HeapArray<u8>>::Some(fresh)
        },
    }
}
''').replace("MAIN",'''            match loan_read(c) { |r| clone_text(r) } { None => { unit }, Some(d) => { release_heap(d) }, };
            end_color(c)'''))
w("87.bad",t87('''fn clone_color(c: Color) -> Color {
    let copy = c;
    end_color(c);
    copy
}
''').replace("MAIN","            end_color(clone_color(c))"))
w("87.esc1",t87('''fn clone_color(c: ref<read,Color>, range: u64) -> Color {
    let copy = read(c);
    copy
}
''').replace("MAIN","            let d = loan_read(c) { |r| clone_color(r, u64(1)) };\n            end_color(d);\n            end_color(c)"))
w("87.esc2",t87('''fn clone_color(c: ref<read,Color>, range: u64) -> Color {
    Color { range: range, text: read(c@text) }
}
''').replace("MAIN","            let d = loan_read(c) { |r| clone_color(r, u64(1)) };\n            end_color(d);\n            end_color(c)"))
# ---- 75 (PR 2511)
def t75(sig,b,call): return '''struct Link { is_target: bool }
fn is_target(s: span<read,u8>, at: usize, n: usize) -> bool {
    if (n != usize(6)) { return false; } else { unit };
    if (at > len(s)) { return false; } else { unit };
    let left = len(s) - at;
    if (n > left) { return false; } else { unit };
    let t = subspan(s, at, n);
    if (read(element(t, usize(0))) != u8(116)) { return false; } else { unit };
    if (read(element(t, usize(1))) != u8(97)) { return false; } else { unit };
    if (read(element(t, usize(2))) != u8(114)) { return false; } else { unit };
    if (read(element(t, usize(3))) != u8(103)) { return false; } else { unit };
    if (read(element(t, usize(4))) != u8(101)) { return false; } else { unit };
    read(element(t, usize(5))) == u8(116)
}
fn finish(%s) -> Option<HeapArray<u8>> {
%s}
fn main() -> unit {
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(b) => {
            let l = Link { is_target: false };
            let r = loan_write(l) { |w| finish(b, false, usize(0), usize(6), w) };
            match r { None => { unit }, Some(k) => { release_heap(k) }, }
        },
    }
}
'''%(sig,b)
sg="buf: HeapArray<u8>, failed: bool, at: usize, n: usize, out: ref<write,Link>"
chk="    let t = loan_read(buf) { |r| is_target(array_span(r), at, n) };\n    store(out@is_target, t);\n"
w("75.bad",t75(sg,"    if (failed) { release_heap(buf) } else { unit };\n"+chk+"    Option<HeapArray<u8>>::Some(buf)\n",0))
w("75.ok",t75(sg,"    if (failed) { release_heap(buf); return Option<HeapArray<u8>>::None; } else { unit };\n"+chk+"    Option<HeapArray<u8>>::Some(buf)\n",0))
w("75.esc1",t75(sg,"    if (failed) { release_heap(buf) } else { unit };\n"+chk+"    if (failed) { Option<HeapArray<u8>>::None } else { Option<HeapArray<u8>>::Some(buf) }\n",0))
