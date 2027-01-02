"""cutfuzz.py NEWLANGC (owners|numbers) SEED COUNT: runs the C of a cut copy beside the generator's own run of the source, faults and all.
Wrong is: a run of the copy that ends with no stop where the source has a fault, or says anything else than the source;
a stop after the fault, or after another history than that of the source. A stop where the source has no fault is counted, not wrong:
it is what makes a stop a question ("can it be met? is it an error?") and not an answer."""
import collections, itertools, os, random, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "prove"))
import cut
class Fault(Exception): pass
class Back(Exception): pass
HEAD = """struct R { x: u64 }
unchecked extern(c) fn host_get(index: u64) -> u64;
unchecked extern(c) fn host_out(a: u64) -> unit;
fn close(at: ptr<R>, room: Allocation, life: LifetimeDomain) -> unit {
    let place = loan_exclusive_read(life) { |e| destroy(at, e) };
    finalize_domain(life);
    deallocate(room, erase_slot<R>(place))
}
fn look(at: ptr<R>, life: ref<read,LifetimeDomain>) -> u64 { let r = ref_from_ptr(read, at, life); read(r@x) }
export(c) fn f() -> unit {
"""
class Owners:
    """Up to three owners that are made, looked at and given back, in branches too; some steps are wrong or missing."""
    def __init__(s, seed):
        r = s.r = random.Random(seed); s.n = r.randint(1, 3); s.wrong = r.choice([0.0, .1, .1, .25]); s.k = 0; t = HEAD; s.fail = []
        for i in range(s.n):
            shut = [j for j in range(i) if r.random() >= s.wrong]; s.fail.append(shut)
            t += f"    let g{i} = match try_allocate_one<R>() {{ None => {{ {''.join(f'close(p{j}, r{j}, l{j}); ' for j in shut)}host_out(u64({90 + i})); return unit; }}, Some(g) => {{ g }}, }};\n"
            t += f"    let OneBacking {{ allocation: r{i}, raw: w{i} }} = g{i}; let l{i} = lifetime_domain(); let e{i} = into_slot<R>(w{i}); let v{i} = host_get(u64({10 + i}));\n    let p{i} = loan_read(l{i}) {{ |s| initialize(e{i}, R {{ x: v{i} }}, s) }};\n"
        s.body = s.steps(3, set(range(s.n)), True); s.text = t + s.show(s.body, "    ") + "}\n"
    def steps(s, depth, open_, last):
        """The open owners are known here; now and then a step forgets that."""
        r, out = s.r, []
        for _ in range(r.randint(1, 4)):
            k = r.random(); bad = r.random() < s.wrong; i = r.randrange(s.n)
            if k < .3: out.append(("look", i)) if bad or i in open_ else None
            elif k < .5:
                if bad or i in open_: out.append(("close", i)); open_.discard(i)
            elif k < .65: s.k += 1; out.append(("say", s.k))
            elif depth:
                a, b = set(open_), set(open_); A = s.steps(depth - 1, a, False)
                if r.random() < .3: A += s.end(a) + [("return",)]; B = s.steps(depth - 1, b, False) if r.random() < .5 else []; open_ &= b
                else:
                    B = s.steps(depth - 1, b, False); both = a & b
                    A += [("close", i) for i in sorted(a - both) if r.random() >= s.wrong]; B += [("close", i) for i in sorted(b - both) if r.random() >= s.wrong]; open_ &= both
                out.append(("if", r.randrange(3), A, B))
        return out + (s.end(open_) if last else [])
    def end(s, open_): x = [("close", i) for i in sorted(open_) if s.r.random() >= s.wrong]; s.r.shuffle(x); return x
    def show(s, B, pad):
        o = ""
        for b in B:
            o += pad + {"look": lambda: "host_out(loan_read(l%d) { |s| look(p%d, s) });" % (b[1], b[1]), "close": lambda: "close(p%d, r%d, l%d);" % ((b[1],) * 3), "say": lambda: f"host_out(u64({b[1]}));", "return": lambda: "return unit;",
                "if": lambda: f"if (host_get(u64({b[1]})) == u64(1)) {{\n{s.show(b[2], pad + '    ')}{pad}}} else {{\n{s.show(b[3], pad + '    ')}{pad}}};"}[b[0]]() + "\n"
        return o
    def run(s, given, fail):
        """(what is said, the fault or None)"""
        said = []; open_ = set()
        def go(B):
            for b in B:
                if b[0] == "look":
                    if b[1] not in open_: raise Fault("use after give-back")
                    said.append(given[10 + b[1]])
                elif b[0] == "close":
                    if b[1] not in open_: raise Fault("second give-back")
                    open_.discard(b[1])
                elif b[0] == "say": said.append(b[1])
                elif b[0] == "return": raise Back
                else: go(b[2] if given[b[1]] == 1 else b[3])
        try:
            for i in range(s.n):
                if fail == i + 1:
                    open_ -= set(s.fail[i]); said.append(90 + i); raise Back
                open_.add(i)
            go(s.body)
        except Back: pass
        except Fault as e: return said, str(e)
        return said, "leak" if open_ else None
    def inputs(s):
        for bits in itertools.product((0, 1), repeat=3):
            for fail in range(0, s.n + 1): yield {**dict(enumerate(bits)), **{10 + i: 1000 + i for i in range(3)}}, fail
DRIVER = """#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "host.h"
void f(void); static uint64_t in[16]; static int nth, fail, made, gone; void *__real_malloc(size_t); void __real_free(void *);
void *__wrap_malloc(size_t n) { if (++nth == fail) return 0; made++; return __real_malloc(n); }
void __wrap_free(void *p) { if (p) gone++; __real_free(p); }
uint64_t host_get(uint64_t i) { return in[i]; }
static char line[9999]; static int at;
void host_out(uint64_t a) { at += sprintf(line + at, "%d ", (int)a); }
static void done(const char *w, int n) { char b[10100]; int k = sprintf(b, "%s%s %d\\n", line, w, n); fwrite(b, 1, k, stdout); fflush(stdout); _Exit(0); }
STOPS
int main(int c, char **v) { fail = atoi(v[1]); in[0] = atoi(v[2]); in[1] = atoi(v[3]); in[2] = atoi(v[4]); for (int i = 0; i < 3; i++) in[10 + i] = 1000 + i; f(); done("end", made - gone); }
"""
def owners(job):
    cc, seed = job; p = Owners(seed); n = collections.Counter(); bad = []
    copy, stops, why = cut.cut(cc, p.text)
    if why: n["programs not cut: " + why.split(" ", 1)[1].split(":")[0]] += 1; return n, bad
    n["programs cut" if stops else "programs accepted"] += 1
    for x in stops: n["stop for " + x[3]] += 1
    with tempfile.TemporaryDirectory() as d:
        w = lambda f, t: open(f"{d}/{f}", "w").write(t); w("a.nl", copy); K = range(1, len(stops) + 1)
        w("host.h", "#include <stdint.h>\nuint64_t host_get(uint64_t);\nvoid host_out(uint64_t);\n" + "".join(f"void refused_{k}(void);\n" for k in K))
        w("d.c", DRIVER.replace("STOPS", "".join(f'void refused_{k}(void) {{ done("stop", {k}); }}\n' for k in K)))
        r = subprocess.run([cc, "--emit-c-library", "a", "a.nl", "--c-header", "host.h"], cwd=d, capture_output=True, text=True)
        if r.returncode: return n, [(seed, "no C", r.stderr)]
        r = subprocess.run("gcc-14 -w -O0 -Wl,--wrap=malloc,--wrap=free a.c a_extern.c d.c -o d", shell=True, cwd=d, capture_output=True, text=True)
        if r.returncode: return n, [(seed, "no build", r.stderr[:500])]
        for given, fail in p.inputs():
            said, fault = p.run(given, fail); q = subprocess.run([d + "/d", str(fail)] + [str(given[i]) for i in range(3)], capture_output=True, text=True); o = q.stdout.split(); n["runs"] += 1
            if len(o) < 2: bad.append((seed, given, fail, "crash", q.returncode)); continue
            got, how, k = [int(x) for x in o[:-2]], o[-2], int(o[-1])
            if how == "end":
                n["ends, no fault in the source"] += 1
                if got != said or fault or k: bad.append((seed, given, fail, got, said, fault, k))
            else:
                n["stopped, the source has a fault (%s)" % fault if fault else "stopped, no fault in the source"] += 1
                if got != said[:len(got)]: bad.append((seed, given, fail, "history", got, said))
    return n, bad
def numbers(job):
    import fuzz
    cc, seed = job; n = collections.Counter(); bad = []; rnd = random.Random(seed * 7 + 1)
    class P(fuzz.Program):
        def must(s, lines, runs, pad, text, test):
            if sys._getframe(1).f_code.co_name == "compute" and " && " not in text and rnd.random() < .3:   # a guard with && asks for more than the operation needs
                n["guards left out"] += 1
                def step(e):
                    if not test(e): raise Fault(text)
                runs.append(step)
            else: super().must(lines, runs, pad, text, test)
    p = P(seed); copy, stops, why = cut.cut(cc, p.text, 40)
    if why: n["programs not cut: " + why.split(" ", 1)[1].split(":")[0]] += 1; return n, bad
    n["programs cut" if stops else "programs accepted"] += 1; n["stops with a condition"] += sum(bool(x[1]) for x in stops); n["stops of a path"] += sum(not x[1] for x in stops)
    _, types, result, call = p.functions[-1]; rows = [[rnd.random() < .5 if t == "bool" else p.pick(t) for t in types] for _ in range(30)]
    lit = lambda t, v: "1" if v is True else "0" if v is False else f"({fuzz.C[t]}){v & (1 << 64) - 1}ull"
    with tempfile.TemporaryDirectory() as d:
        w = lambda f, t: open(f"{d}/{f}", "w").write(t); w("a.nl", copy); K = range(1, len(stops) + 1)
        w("host.h", "#include <stdint.h>\n" + "".join(f"void refused_{k}(void);\n" for k in K))
        r = subprocess.run([cc, "--emit-c-library", "a", "a.nl"] + (["--c-header", "host.h"] if stops else []), cwd=d, capture_output=True, text=True)
        if r.returncode and "V1-BACKEND-UNSUPPORTED" in r.stderr and stops: n["programs cut, but no C: a function that never returns"] += 1; return n, bad
        if r.returncode: return n, [(seed, "no C", r.stderr)]
        w("d.c", '#include <stdio.h>\n#include <stdlib.h>\n#include <setjmp.h>\n#include <signal.h>\n#include "a.h"\n#include "host.h"\nstatic sigjmp_buf j;\n' + "".join(f"void refused_{k}(void) {{ siglongjmp(j, {k + 1}); }}\n" for k in K)
          + "static void trap(int s) { siglongjmp(j, 1); }\nint main(void) { signal(SIGABRT, trap); int k;\n" + "".join(f'if (!(k = sigsetjmp(j, 1))) printf("end %llu\\n", (unsigned long long)f({", ".join(map(lit, types, v))})); else printf("%s\\n", k == 1 ? "trap" : "stop");\n' for v in rows) + "}\n")
        r = subprocess.run("gcc-14 -w -O1 a.c d.c -o d" .replace("a.c", "a.c a_extern.c" if stops else "a.c"), shell=True, cwd=d, capture_output=True, text=True)
        if r.returncode: return n, [(seed, "no build", r.stderr[:500])]
        out = subprocess.run([d + "/d"], capture_output=True, text=True).stdout.split("\n")
    for v, o in zip(rows, out):
        n["runs"] += 1
        try: own = "end %d" % (int(call(v)) & (1 << 64) - 1)
        except Fault: own = "fault"
        except fuzz.Trap: own = "trap"
        if o == "stop": n["stopped, the source has a fault" if own == "fault" else "stopped, no fault in the source"] += 1
        elif o == own: n["the same as the source (%s)" % o.split()[0]] += 1
        else: bad.append((seed, v, o, own))
    return n, bad
if __name__ == "__main__":
    cc, kind, first, count = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); N = collections.Counter(); bad = []
    with ProcessPoolExecutor(4) as e:
        for n, b in e.map(globals()[kind], [(cc, s) for s in range(first, first + count)], chunksize=4): N += n; bad += b
    for k, v in sorted(N.items()): print(f"{v:7} {k}")
    print(f"{len(bad):7} wrong"); [print("  ", x) for x in bad[:6]]; sys.exit(bool(bad))
