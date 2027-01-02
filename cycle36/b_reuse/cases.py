#!/usr/bin/env python3
"""What may be kept of an old proof when something else is put in its place (#2698, #2677, Track B).
The right answers were fixed before any tool ran on them. usage:
  cases.py --check NEWLANGC   every version is accepted, and the programs do what the table says of them (no tool for reuse runs)
  cases.py --table            the cases as a table
  cases.py --judge ANSWERS    ANSWERS has lines `case <TAB> question <TAB> keep|recheck|unknown|cannot ask`
Three answers:
  keep     the old conclusion holds on: all that it went by follows from what is shown of the new version
  recheck  all that is needed is there, but the conclusion has to be derived again (by machine or by a person)
  unknown  what is there cannot tell. (A conclusion about a function has its own text, the old record, and of all others only what is shown
           or promised of their new versions: not their bodies, unless the case says so.)
           Ask for a richer record or the body. It is neither a fault of the user nor "there is none"
"""
import collections, json, os, subprocess, sys, tempfile
K, R, U = "keep", "recheck", "unknown"

# ---- A: only the representation changes -------------------------------------------------------------------------------------------
HEAD = "struct Text { data: HeapArray<u8>, n: usize }\n"
NEW_USED = "fn new_text(data: HeapArray<u8>) -> Text { Text { data: data, n: usize(0) } }\n"
SIZE_USED = "fn size(t: ref<read,Text>) -> usize { read(t@n) }\n"
PUSH_USED = """fn push(t: ref<write,Text>, x: u8) -> bool {
    let out = array_span(t@data); let at = read(t@n);
    if (at < len(out)) { store(element(out, at), x); store(t@n, at + usize(1)); true } else { false }
}
"""
COPY = """            let fits = loan_write(big) { |w|
                let to = array_span(w);
                let from = array_span(t@data);
                if (len(from) <= len(to)) { copy_elements(subspan(to, usize(0), len(from)), from); true } else { false }
            };
"""
GROW_USED = """fn grow(t: ref<write,Text>, n: usize) -> bool {
    match try_heap_array<u8>(n) {
        None => { false },
        Some(big) => {
""" + COPY + """            if (fits) { release_heap(replace(t@data, big)); true } else { release_heap(big); false }
        },
    }
}
"""
NEW_ROOM = "fn new_text(data: HeapArray<u8>) -> Text { let all = loan_read(data) { |r| len(array_span(r)) }; Text { data: data, n: all } }\n"
SIZE_ROOM = """fn size(t: ref<read,Text>) -> usize {
    let all = len(array_span(t@data)); let room = read(t@n);
    if (room <= all) { all - room } else { usize(0) }
}
"""
PUSH_ROOM = """fn push(t: ref<write,Text>, x: u8) -> bool {
    let out = array_span(t@data); let all = len(out); let room = read(t@n);
    if (usize(0) < room && room <= all) {
        let at = all - room;
        if (at < all) { store(element(out, at), x); store(t@n, room - usize(1)); true } else { false }
    } else { false }
}
"""
GROW_ROOM = """fn grow(t: ref<write,Text>, n: usize) -> bool {
    match try_heap_array<u8>(n) {
        None => { false },
        Some(big) => {
            let before = len(array_span(t@data)); let room = read(t@n);
            let after = loan_read(big) { |r| len(array_span(r)) };
""" + COPY + """            if (fits && room <= before) {
                let used = before - room;
                release_heap(replace(t@data, big));
                if (used <= after) { store(t@n, after - used); } else { store(t@n, usize(0)); };
                true
            } else { release_heap(big); false }
        },
    }
}
"""
USERS = """fn end_text(t: Text) -> unit { let Text { data, n } = t; release_heap(data) }
fn put2(t: ref<write,Text>, x: u8) -> bool { let a = push(t, x); let b = push(t, x); a && b }
fn same_size(t: ref<write,Text>, n: usize) -> bool { let a = size(t); let ok = grow(t, n); let b = size(t); a == b }
fn raw(t: ref<read,Text>) -> usize { read(t@n) }
fn apart(y: u8) -> u8 { y / u8(2) }
export(c) fn demo() -> u8 {
    match try_heap_array<u8>(usize(4)) {
        None => { u8(2) },
        Some(b) => {
            let t = new_text(b);
            let one = loan_write(t) { |w| push(w, u8(65)) };
            let same = loan_write(t) { |w| same_size(w, usize(6)) };
            end_text(t);
            if (one && same) { u8(1) } else { u8(0) }
        },
    }
}
"""
USED = HEAD + NEW_USED + SIZE_USED + PUSH_USED + GROW_USED + USERS
ROOM = HEAD + NEW_ROOM + SIZE_ROOM + PUSH_ROOM + GROW_ROOM + USERS
WRONG = HEAD + NEW_ROOM + SIZE_ROOM + PUSH_ROOM + GROW_USED + USERS                       # the room stays 3 where it has to be 5
ORDER = USED.replace("store(element(out, at), x); store(t@n, at + usize(1)); true", "store(t@n, at + usize(1)); store(element(out, at), x); true")
NAME = USED.replace("n: usize }", "count: usize }").replace("t@n", "t@count").replace("n: usize(0) }", "count: usize(0) }").replace("{ data, n } = t", "{ data, count } = t")
assert "@n" not in NAME and ORDER != USED

# ---- B: only what is promised outside changes --------------------------------------------------------------------------------------
PROMISE = """unchecked extern(c) fn level(k: u8) -> u8;
unchecked extern(c) fn tone(k: u8) -> u8;
fn next(k: u8) -> u8 { let v = level(k); assert(v < u8(8)); v + u8(1) }
fn sing(k: u8) -> u8 { let v = tone(k); assert(v < u8(8)); v + u8(1) }
fn under(k: u8) -> u8 { assert(k < u8(4)); k }
export(c) fn go(k: u8) -> u8 { under(k) }
fn apart(y: u8) -> u8 { y / u8(2) }
"""
SAID = ["level: the result is below 8", "tone: the result is below 8", "go: C never calls this"]
def said(**new): return "\n".join(x for x in (new.get(s.split(":")[0], s) for s in SAID) if x) + "\n"

PAIRS = {   # name: (old program, new program, old promises, new promises, mode, what changed)
 "A1": (USED, NAME, None, None, "check", "the field has another name"),
 "A2": (USED, ORDER, None, None, "check", "`push` writes its two places in the other order"),
 "A3": (USED, ROOM, None, None, "check", "`n` is now the room that is left, and `grow` sets it right (3 to 5)"),
 "A4": (USED, WRONG, None, None, "check", "`n` is now the room that is left, and `grow` leaves it as it was (3)"),
 "B1": (PROMISE, PROMISE, said(), said(level="level: the result is below 4"), "check", "`level` promises more"),
 "B2": (PROMISE, PROMISE, said(), said(level="level: the result is below 16"), "check", "`level` promises less"),
 "B3": (PROMISE, PROMISE, said(), said(tone="tone: the result is below 16"), "check", "only `tone` promises less"),
 "B4": (PROMISE, PROMISE, said(), said(go="go: C may call this at any time"), "check", "only the promise about the entry changes"),
 "B5": (PROMISE, PROMISE, said(), said(level=""), "check", "nothing is said of `level` any more"),
 "B6": (PROMISE, PROMISE, said(), "\n".join(reversed(SAID)) + "\n", "check", "the lines come in another order"),
 "B7": (PROMISE, PROMISE, said(), said(level="level: the result is below 16"), "assume", "`level` promises less, and asserts are assumed"),
}

# (case, question, evidence, answer, why). A question is function/what: `safe` are the rows that the machine shows, `assert` is "it never fails",
# `promise` is what a person showed of the function (the evidence says whether that was shown again for the new version).
SAME = "`grow` leaves the size as it was"; NO, YES, ROOMS = "not shown again", "shown again", "told: `n` is the room"
ROWS = [
 ("A1", "put2/safe", "", K, "a field is a part in the structure, and its name is not what the proof went by (§28)"),
 ("A1", "push/safe", "", K, "the same"),
 ("A1", "raw/promise", "", K, "the same part with the same meaning"),
 ("A1", "same_size/promise", "", K, "the same"),
 ("A1", "apart/safe", "", K, "it touches nothing of it"),
 ("A2", "push/safe", "", R, "another body: the machine has to look again"),
 ("A2", "push/promise", "", R, "another body: what it does has to be shown again"),
 ("A2", "put2/safe", "", K, "the same signature and the same effects of `push`"),
 ("A2", "put2/promise", NO, U, "it went by what `push` does, and nobody has shown that of the new body"),
 ("A2", "put2/promise", YES, K, "its own text is the same, and what it went by is shown again"),
 ("A2", "same_size/promise", "", K, "it does not go by `push`"),
 ("A2", "raw/promise", NO, U, "it goes by this: `n` is the size. `push` writes `n`, and nobody has shown that of the new body"),
 ("A2", "raw/promise", YES, K, "`n` is still the size"),
 ("A3", "put2/safe", "", K, "the effects that it went by still follow"),
 ("A3", "same_size/safe", "", K, "`grow` now changes `n` too, but the caller holds nothing that this ends"),
 ("A3", "grow/promise", "", R, "another body"),
 ("A3", "same_size/promise", NO, U, "`" + "grow` may or may not leave the size as it was; the summary has no word for it"),
 ("A3", "same_size/promise", YES, K, SAME + ", and the caller went by this only"),
 ("A3", "raw/promise", NO, U, "nobody has told what `n` means now"),
 ("A3", "raw/promise", ROOMS, R, "the same text, but the field now means something else; the size is not the field"),
 ("A3", "apart/safe", "", K, "it touches nothing of it"),
 ("A4", "put2/safe", "", K, "the same effects, and nothing is unsafe"),
 ("A4", "grow/promise", ROOMS, R, "the same text and the same summary of `grow`, but `n` means something else. To show it again must fail"),
 ("A4", "same_size/promise", NO, U, "the same summary as before tells nothing of the size"),
 ("A4", "raw/promise", ROOMS, R, "the same text, another meaning"),
 ("A4", "apart/safe", "", K, "it touches nothing of it"),
 ("B1", "next/assert", "", R, "both promises are there; that below 4 gives below 8 is still to be shown"),
 ("B1", "next/safe", "", K, "the assert is run, so the sum is right whatever C does"),
 ("B1", "sing/assert", "", K, "it goes by `tone`"),
 ("B1", "under/assert", "", K, "it goes by what is said of `go`"),
 ("B1", "apart/safe", "", K, "it goes by nobody"),
 ("B2", "next/assert", "", R, "below 16 does not give below 8. To show it again must fail"),
 ("B2", "next/safe", "", K, "the assert is run"),
 ("B2", "sing/assert", "", K, "it goes by `tone`"),
 ("B3", "next/assert", "", K, "it goes by `level`"),
 ("B3", "sing/assert", "", R, "what it goes by says less"),
 ("B4", "under/assert", "", R, "that it is never called was all that it had"),
 ("B4", "next/assert", "", K, "it goes by `level`"),
 ("B4", "under/safe", "", K, "it was shown for every call"),
 ("B5", "next/assert", "", U, "nothing is said: neither that it is below 8 nor that it is not"),
 ("B5", "next/safe", "", K, "the assert is run"),
 ("B5", "sing/assert", "", K, "it goes by `tone`"),
 ("B6", "next/assert", "", K, "the same is said"),
 ("B6", "sing/assert", "", K, "the same is said"),
 ("B6", "under/assert", "", K, "the same is said"),
 ("B7", "next/assert", "", R, "what it goes by says less"),
 ("B7", "next/safe", "", R, "here nothing stops the sum if the assert is false, so it goes by the assert"),
]

# ---- C: an old summary is asked about a new kind of effect --------------------------------------------------------------------------
# `effects` are the words of today. `covers` is not a format that we propose: it says for a record what it is complete for, as
# {kind: [which targets, which ways]}. Where a kind is not in it, the record says nothing of that kind.
OLD = {"Change": ["parameters", "every way"], "Reset": ["parameters", "every way"], "EndRoot": ["parameters", "every way"]}     # §13.5
size = dict(function="size", effects=[], covers=OLD); grow = dict(function="grow", effects=[["Exchange", "t", "data"]], covers=dict(OLD, Exchange=OLD["Change"]))
ASKS = [   # (case, record, is the body there, question, answer, why)
 ("C1", grow, False, "does it get memory on its way?", U, "the record has no word for it. Today `grow` does, also where it gives false"),
 ("C2", size, False, "does it get memory on its way?", U, "`size` does not, but the record cannot tell: an empty list is not an answer to a question that nobody asked"),
 ("C3", size, True, "does it get memory on its way?", R, "the body is there, so look"),
 ("C4", grow, True, "does it get memory on its way?", R, "the body is there, so look"),
 ("C5", size, False, "does it change or end something of t?", K, "the kinds, the targets and the ways are complete, so an empty list means none (§13.5b)"),
 ("C6", grow, False, "may it put something else at t@data?", K, "the record says so"),
 ("C7", dict(function="far", effects=["Unknown"], covers={}), False, "does it change or end something of t?", U, "the record says that it does not know"),
 ("C8", size, False, "does the old conclusion of a caller hold on, which asked only for changes of t, now that `gets memory` is a kind?", K, "a new question takes nothing from an old answer"),
 ("C9", dict(size, covers=dict(OLD, Memory=["all", "every way"])), False, "does it get memory on its way?", K, "complete for this kind, all targets and every way, and there is none"),
 ("C10", dict(grow, covers=dict(OLD, Memory=["all", "normal exits"]), held=[]), False, "does it get memory on its way?", U, "what is left at the exits does not tell what came and went"),
 ("C11", dict(grow, covers=dict(OLD, Memory=["all", "normal exits"]), held=[]), False, "is there more memory to give back after it came back?", K, "this is what the record is complete for"),
 ("C12", dict(size, covers=dict(OLD, CallsC=["parameters", "every way"])), False, "does it call C at all?", U, "complete only for what the parameters reach"),
 ("C13", dict(function="both", effects=[["Takes", "A"], ["Takes", "B"]], covers={"Takes": ["all", "every way"]}), False, "is A always taken before B?", U, "the order is lost. This is neither a wrong order nor a deadlock"),
 ("C14", dict(function="both", effects=[["Takes", "A", "while", []], ["Takes", "B", "while", ["A"]]], covers={"Takes": ["all", "every way"], "Takes while": ["all", "every way"]}), False, "is A always taken before B?", K, "what is held is told where each one is asked for, also where it waits for ever"),
 ("C15", dict(function="both", effects=[["Takes", "A", "while", []], ["Takes", "B", "while", ["A"]]], covers={"Takes": ["all", "normal exits"], "Takes while": ["all", "normal exits"]}), False, "is A always taken before B?", U, "the way that waits and never comes back is not in it"),
 ("C16", dict(function="later", effects=[["Shifts", "t", "data"]], covers=dict(OLD, Shifts=["parameters", "every way"])), False, "does it change or end something of t? (a reader that does not know `Shifts`)", U, "a word that the reader does not know may be one of these. It must not be passed over"),
]
DESK = {"C13", "C14", "C15"}     # Pank has no locks: these are for the rule only, and no tool is asked for them

def rows(): return [(c, q + (" | " + e if e else ""), a, w) for c, q, e, a, w in ROWS] + [(c, q, a, w) for c, _, _, q, a, w in ASKS]

def check(cc):
    bad = 0; d = tempfile.mkdtemp()
    def run(name, text, mode):
        p = f"{d}/{name}.nl"; open(p, "w").write(text); r = subprocess.run([cc, "--contracts=" + mode, "--check", p], capture_output=True, text=True); return r.returncode == 0 or print(name, r.stderr[:400])
    for n, (a, b, x, y, m, _) in PAIRS.items():
        for v, t in (("old", a), ("new", b)): bad += not run(n + v, t, m)
        assert (a == b) == (n[0] == "B") and (x == y) == (n[0] == "A"), n
    for n, t, want in (("used", USED, 1), ("name", NAME, 1), ("order", ORDER, 1), ("room", ROOM, 1), ("wrong", WRONG, 0)):   # 1: the size stayed
        open(f"{d}/{n}.nl", "w").write(t); o = f"{d}/lib_{n}"; subprocess.run([cc, "--emit-c-library", o, f"{d}/{n}.nl"], check=True)
        open(f"{d}/m.c", "w").write(f'#include <stdio.h>\n#include "lib_{n}.h"\nint main(void) {{ printf("%u", (unsigned)demo()); return 0; }}\n')
        subprocess.run(["clang", "-std=c17", "-O1", "-o", f"{d}/m", f"{d}/m.c", o + ".c", "-I", d], check=True); got = int(subprocess.run([f"{d}/m"], capture_output=True, text=True, check=True).stdout)
        print("demo", n, got, "ok" if got == want else "BAD"); bad += got != want
    for g in "ABC":                                                 # no single answer may be right for all of a group
        n = collections.Counter(a for c, _, a, _ in rows() if c[0] == g); print("group", g, dict(n)); bad += len(n) < 3
    print("BAD" if bad else "ok"); return bad

def judge(got):
    """FALSE KEEP must be 0. All that is `keep` has to be kept, and `unknown` must be told as such. What cannot be asked is counted, and never as right."""
    T = collections.defaultdict(collections.Counter); wrong = []
    for c, q, a, _ in rows():
        g = got.get((c, q), "cannot ask"); k = "right" if g == a else "cannot ask" if g == "cannot ask" else "FALSE KEEP" if g == K else {K: "looked at again for nothing", U: "not told that it cannot tell", R: "asks for more, though all is there"}[a]
        T[c[0]][k] += 1; k == "right" or wrong.append((c, q, "want " + a, "got " + g))
    for g in "ABC": print(g, dict(T[g]), "PASS" if set(T[g]) == {"right"} else "not yet")
    return wrong

if __name__ == "__main__":
    if sys.argv[1] == "--check": sys.exit(check(os.path.abspath(sys.argv[2])))
    if sys.argv[1] == "--table":
        say = {K: "維持", R: "再検査", U: "情報不足"}
        for c, q, a, w in rows(): print(f"| {c} | {q.replace(' | ', '（') + ('）' if ' | ' in q else '')} | {say[a]} | {w} |")
    if sys.argv[1] == "--judge":
        for w in judge({tuple(l.rstrip("\n").split("\t")[:2]): l.rstrip("\n").split("\t")[2] for l in open(sys.argv[2])}): print(*w, sep="\t")
    if sys.argv[1] == "--single":                                   # a tool that always says the same must pass in no group
        for x in (K, R, U): print("always", x); judge({(c, q): x for c, q, _, _ in rows()})
