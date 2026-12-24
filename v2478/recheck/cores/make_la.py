"""被害の核（LとA）。python3 -I make_la.py OUT  → OUT/<CVE>/{ok,bad,alt}.{c,nl}
どれも、確保した struct を指すポインタの寿命だけを残した縮小版。OpenSSL、通信、スレッド、コールバックは落としてある。"""
import pathlib, sys

O = pathlib.Path(sys.argv[1])
H = "#include <stdbool.h>\n#include <stddef.h>\n#include <stdint.h>\n#include <stdlib.h>\n#include <string.h>\n"


def rep(text, *pairs):
    for a, b in pairs:
        assert text.count(a) == 1, (text.count(a), a)
        text = text.replace(a, b)
    return text


def out(cve, lang, main, **kinds):
    for k, core in kinds.items():
        p = O / cve / f"{k}.{lang}"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text((H + core.strip("\n") + "\n// ---- main\n" if lang == "c" else core.strip("\n") + "\n\n") + main.strip("\n") + "\n")


def with_one(ty, init, body, var="p", owner="own", life="d", ind=""):
    """ty を1つ確保して body を続ける main の部品"""
    return f"""{ind}match try_allocate_one<{ty}>() {{
{ind}    None => {{ unit }},
{ind}    Some(g) => {{
{ind}        let OneBacking {{ allocation, raw }} = g;
{ind}        let {owner} = allocation;
{ind}        let {life} = lifetime_domain();
{ind}        let {var} = loan_read({life}) {{ |s| initialize(into_slot<{ty}>(raw), {init}, s) }};
{body}
{ind}        unit
{ind}    }},
{ind}}}"""


# 2016-5421：解放した接続を、easyが指したままにする
C = """
struct conn {
    uint32_t id;
};

struct easy {
    struct conn *conn;
};

void cleanup(struct easy *e)
{
    struct conn *c = e->conn;
    CLEARfree(c);
}

uint32_t perform(const struct easy *e)
{
    return e->conn ? e->conn->id : 0;
}
"""
CM = """
int main(void)
{
    struct conn *c = malloc(sizeof *c);
    if (!c)
        return 0;
    c->id = 7;
    struct easy e = {c};
    cleanup(&e);
    return perform(&e) == 0 ? 0 : 1;
}
"""
out("CVE-2016-5421", "c", CM, ok=C.replace("CLEAR", "e->conn = NULL;\n    "), bad=C.replace("CLEAR", ""), alt=rep(C.replace("CLEAR", ""), ("    free(c);\n", "    free(c);\n    e->conn = NULL;\n")))
P = """
struct Conn { id: u32 }
struct Easy { conn: Option<ptr<Conn>> }

fn cleanup(e: ref<write,Easy>, c: ptr<Conn>, own: Allocation, life: LifetimeDomain) -> LifetimeDomain {
    CLEARlet empty = loan_exclusive_read(life) { |z| destroy(c, z) };
    deallocate(own, erase_slot<Conn>(empty));
    life
}

fn perform(e: ref<read,Easy>, s: ref<read,LifetimeDomain>) -> u32 {
    match read(e@conn) {
        None => { u32(0) },
        Some(c) => { let r = ref_from_ptr(read, c, s); read(r@id) },
    }
}
"""
PM = "fn main() -> unit {\n" + with_one("Conn", "Conn { id: u32(7) }", """            let e = Easy { conn: Option<ptr<Conn>>::Some(p) };
            let d2 = loan_write(e) { |w| cleanup(w, p, own, d) };
            let x = loan_read(d2) { |s| loan_read(e) { |r| perform(r, s) } };
            assert(x == u32(0));
            finalize_domain(d2);""", ind="    ") + "\n}\n"
clear = "store(e@conn, Option<ptr<Conn>>::None);\n"
out("CVE-2016-5421", "nl", PM, ok=P.replace("CLEAR", clear + "    "), bad=P.replace("CLEAR", ""),
    alt=rep(P.replace("CLEAR", ""), ("(own, erase_slot<Conn>(empty));\n", "(own, erase_slot<Conn>(empty));\n    " + clear)))

# 2016-8623：共有のcookieを指す参照を返し、別の所がそのcookieを解放する（スレッドは落とし、順に並べた）
C = """
struct cookie {
    uint32_t value;
};

TAKE

uint32_t send_after(struct cookie *c)
{
    HELD = take(c);
    free(c);
    return USE;
}
"""
CM = """
int main(void)
{
    struct cookie *c = malloc(sizeof *c);
    if (!c)
        return 0;
    c->value = 7;
    return send_after(c) == 7 ? 0 : 1;
}
"""
ok = C.replace("TAKE", "uint32_t take(const struct cookie *c)\n{\n    return c->value;\n}").replace("HELD", "uint32_t held").replace("USE", "held")
out("CVE-2016-8623", "c", CM, ok=ok,
    bad=C.replace("TAKE", "const struct cookie *take(const struct cookie *c)\n{\n    return c;\n}").replace("HELD", "const struct cookie *held").replace("USE", "held->value"),
    alt=C.replace("TAKE", "struct cookie take(const struct cookie *c)\n{\n    return *c;\n}").replace("HELD", "struct cookie held").replace("USE", "held.value"))
P = """
struct Cookie { value: u32 }

TAKE

fn send_after(c: ptr<Cookie>, own: Allocation, life: LifetimeDomain) -> u32 {
    let held = loan_read(life) { |s| take_from(c, s) };
    let empty = loan_exclusive_read(life) { |z| destroy(c, z) };
    deallocate(own, erase_slot<Cookie>(empty));
    USE
}
"""
PM = "fn main() -> unit {\n" + with_one("Cookie", "Cookie { value: u32(7) }", "            let x = send_after(p, own, d);\n            assert(x == u32(7));", ind="    ") + "\n}\n"
out("CVE-2016-8623", "nl", PM,
    ok=P.replace("TAKE", "fn take_from(c: ptr<Cookie>, s: ref<read,LifetimeDomain>) -> u32 {\n    let r = ref_from_ptr(read, c, s);\n    read(r@value)\n}").replace("USE", "finalize_domain(life);\n    held"),
    bad=P.replace("TAKE", "fn take_from(c: ptr<Cookie>, s: ref<read,LifetimeDomain>) -> ptr<Cookie> {\n    c\n}").replace("USE", "let v = loan_read(life) { |s| let r = ref_from_ptr(read, held, s); read(r@value) };\n    finalize_domain(life);\n    v"),
    alt=P.replace("TAKE", "fn take_from(c: ptr<Cookie>, s: ref<read,LifetimeDomain>) -> Cookie {\n    let r = ref_from_ptr(read, c, s);\n    Cookie { value: read(r@value) }\n}").replace("USE", "finalize_domain(life);\n    held@value"))

# 2023-28319：指紋を解放してから、誤りの文に使う
C = """
struct print {
    uint32_t hash;
};

uint32_t check(struct print *p, uint32_t want)
{
    BODY
}
"""
CM = """
int main(void)
{
    struct print *p = malloc(sizeof *p);
    if (!p)
        return 0;
    p->hash = 7;
    return check(p, 9) == 7 ? 0 : 1;
}
"""
out("CVE-2023-28319", "c", CM,
    ok=C.replace("BODY", "uint32_t shown = 0;\n    if (p->hash != want)\n        shown = p->hash;\n    free(p);\n    return shown;"),
    bad=C.replace("BODY", "if (p->hash != want) {\n        free(p);\n        return p->hash;\n    }\n    free(p);\n    return 0;"),
    alt=C.replace("BODY", "if (p->hash != want) {\n        uint32_t shown = p->hash;\n        free(p);\n        return shown;\n    }\n    free(p);\n    return 0;"))
P = """
struct Print { hash: u32 }

fn check(p: ptr<Print>, own: Allocation, life: LifetimeDomain, want: u32) -> u32 {
    let seen = loan_read(life) { |s| let r = ref_from_ptr(read, p, s); read(r@hash) };
    BODY
}
"""
FREE = "let empty = loan_exclusive_read(life) { |z| destroy(p, z) };\nIdeallocate(own, erase_slot<Print>(empty));\nI"
RD = "loan_read(life) { |s| let r = ref_from_ptr(read, p, s); read(r@hash) }"
PM = "fn main() -> unit {\n" + with_one("Print", "Print { hash: u32(7) }", "            let x = check(p, own, d, u32(9));\n            assert(x == u32(7));", ind="    ") + "\n}\n"
F4, F8 = FREE.replace("I", "    "), FREE.replace("I", "        ")
out("CVE-2023-28319", "nl", PM,
    ok=P.replace("BODY", "let shown = if (seen != want) { " + RD + " } else { u32(0) };\n    " + F4 + "finalize_domain(life);\n    shown"),
    bad=P.replace("BODY", "if (seen != want) {\n        " + F8 + "let shown = " + RD + ";\n        finalize_domain(life);\n        shown\n    } else {\n        " + F8 + "finalize_domain(life);\n        u32(0)\n    }"),
    alt=P.replace("BODY", "if (seen != want) {\n        let shown = " + RD + ";\n        " + F8 + "finalize_domain(life);\n        shown\n    } else {\n        " + F8 + "finalize_domain(life);\n        u32(0)\n    }"))

# 2026-111878：接続が使う部品（provider）を、接続より先にeasyが解放する
C = """
struct provider {
    uint32_t state;
};

struct tls {
    struct provider *prov;
};

uint32_t shutdown_tls(struct tls *t)
{
    return t->prov->state;
}

uint32_t teardown(struct tls *t, struct provider *p)
{
    BODY
}
"""
CM = """
int main(void)
{
    struct provider *p = malloc(sizeof *p);
    if (!p)
        return 0;
    p->state = 7;
    struct tls t = {p};
    return teardown(&t, p) == 7 ? 0 : 1;
}
"""
out("CVE-2026-111878", "c", CM, ok=C.replace("BODY", "uint32_t r = shutdown_tls(t);\n    free(p);\n    return r;"), bad=C.replace("BODY", "free(p);\n    return shutdown_tls(t);"))
out("CVE-2026-111878", "c", CM.replace("teardown(&t, p)", "teardown(&t)"),
    alt=rep(C, ("    return t->prov->state;\n", "    uint32_t r = t->prov->state;\n    free(t->prov);\n    t->prov = NULL;\n    return r;\n")).replace(", struct provider *p)", ")").replace("BODY", "return shutdown_tls(t);"))
P = """
struct Provider { state: u32 }
struct Tls { prov: Option<ptr<Provider>> }

fn shutdown_tls(t: ref<read,Tls>, s: ref<read,LifetimeDomain>) -> u32 {
    match read(t@prov) {
        None => { u32(0) },
        Some(p) => { let r = ref_from_ptr(read, p, s); read(r@state) },
    }
}

fn teardown(t: ref<read,Tls>, p: ptr<Provider>, own: Allocation, life: LifetimeDomain) -> u32 {
    BODY
}
"""
FREE = "let empty = loan_exclusive_read(life) { |z| destroy(p, z) };\n    deallocate(own, erase_slot<Provider>(empty));\n    "
USE = "let r = loan_read(life) { |s| shutdown_tls(t, s) };\n    "
PM = "fn main() -> unit {\n" + with_one("Provider", "Provider { state: u32(7) }", "            let t = Tls { prov: Option<ptr<Provider>>::Some(p) };\n            let x = loan_read(t) { |r| teardown(r, p, own, d) };\n            assert(x == u32(7));", ind="    ") + "\n}\n"
ALT = """
struct Provider { state: u32 }
struct Tls { prov: ptr<Provider>, own: Allocation, life: LifetimeDomain }

fn shutdown_tls(t: Tls) -> u32 {
    let Tls { prov, own, life } = t;
    let r = loan_read(life) { |s| let q = ref_from_ptr(read, prov, s); read(q@state) };
    let empty = loan_exclusive_read(life) { |z| destroy(prov, z) };
    deallocate(own, erase_slot<Provider>(empty));
    finalize_domain(life);
    r
}

fn teardown(t: Tls) -> u32 {
    shutdown_tls(t)
}
"""
out("CVE-2026-111878", "nl", PM, ok=P.replace("BODY", USE + FREE + "finalize_domain(life);\n    r"), bad=P.replace("BODY", FREE + USE + "finalize_domain(life);\n    r"))
out("CVE-2026-111878", "nl", PM.replace("            let t = Tls { prov: Option<ptr<Provider>>::Some(p) };\n            let x = loan_read(t) { |r| teardown(r, p, own, d) };", "            let t = Tls { prov: p, own: own, life: d };\n            let x = teardown(t);"), alt=ALT)

# 2026-125700 と 2026-92388 と 2026-3805：借りたポインタを写し、元が先に消える
C125 = """
struct slist {
    uint32_t data;
};

struct easy {
    struct slist *headers;
};

DUP

uint32_t run(struct easy *src)
{
    struct easy copy = {NULL};
    if (!dup(&copy, src))
        return 0;
    free(src->headers);
    src->headers = NULL;
    uint32_t sent = copy.headers->data;
    ENDreturn sent;
}
"""
CM = """
int main(void)
{
    struct slist *h = malloc(sizeof *h);
    if (!h)
        return 0;
    h->data = 7;
    struct easy e = {h};
    uint32_t x = run(&e);
    return x == 7 || x == 0 ? 0 : 1;
}
"""
deep = """bool dup(struct easy *dst, const struct easy *src)
{
    dst->headers = malloc(sizeof *dst->headers);
    if (!dst->headers)
        return false;
    EXPR
    return true;
}"""
out("CVE-2026-125700", "c", CM, ok=C125.replace("DUP", deep.replace("EXPR", "*dst->headers = *src->headers;")).replace("END", "free(copy.headers);\n    "),
    bad=C125.replace("DUP", "bool dup(struct easy *dst, const struct easy *src)\n{\n    *dst = *src;\n    return true;\n}").replace("END", ""),
    alt=C125.replace("DUP", deep.replace("EXPR", "dst->headers->data = src->headers->data;")).replace("END", "free(copy.headers);\n    "))
# 関数の中で2つめを確保し、失敗と成功の両方の腕で引数の h を解放する形は断られる（alt）。ok では確保を呼出し側へ移した
P = """
struct Slist { data: u32 }

fn run(h: ptr<Slist>, own: Allocation, life: LifetimeDomain, g: OneBacking) -> u32 {
    let OneBacking { allocation, raw } = g;
    let data = loan_read(life) { |s| let r = ref_from_ptr(read, h, s); read(r@data) };
    let copy = loan_read(life) { |s| initialize(into_slot<Slist>(raw), Slist { data: data }, s) };
    FREElet sent = loan_read(life) { |s| let r = ref_from_ptr(read, copy, s); read(r@data) };
    let e2 = loan_exclusive_read(life) { |z| destroy(copy, z) };
    deallocate(allocation, erase_slot<Slist>(e2));
    finalize_domain(life);
    sent
}
"""
PALT = """
struct Slist { data: u32 }

fn run(h: ptr<Slist>, own: Allocation, life: LifetimeDomain) -> u32 {
    match try_allocate_one<Slist>() {
        None => {
            let e1 = loan_exclusive_read(life) { |z| destroy(h, z) };
            deallocate(own, erase_slot<Slist>(e1));
            finalize_domain(life);
            return u32(0);
        },
        Some(g) => {
            let OneBacking { allocation, raw } = g;
            let data = loan_read(life) { |s| let r = ref_from_ptr(read, h, s); read(r@data) };
            let copy = loan_read(life) { |s| initialize(into_slot<Slist>(raw), Slist { data: data }, s) };
            FREElet sent = loan_read(life) { |s| let r = ref_from_ptr(read, copy, s); read(r@data) };
            let e2 = loan_exclusive_read(life) { |z| destroy(copy, z) };
            deallocate(allocation, erase_slot<Slist>(e2));
            finalize_domain(life);
            sent
        },
    }
}
"""
f = lambda sep: f"let e1 = loan_exclusive_read(life) {{ |z| destroy(h, z) }};{sep}deallocate(own, erase_slot<Slist>(e1));{sep}"
BAD = """
struct Slist { data: u32 }

fn dup(h: ptr<Slist>) -> ptr<Slist> {
    h
}

fn run(h: ptr<Slist>, own: Allocation, life: LifetimeDomain) -> u32 {
    let copy = dup(h);
    FREE1let sent = loan_read(life) { |s| let r = ref_from_ptr(read, copy, s); read(r@data) };
    finalize_domain(life);
    sent
}
"""
PM = "fn main() -> unit {\n" + with_one("Slist", "Slist { data: u32(7) }", "            let x = run(p, own, d);\n            if (x == u32(0)) { unit } else { assert(x == u32(7)) };", ind="    ") + "\n}\n"
OKM = "fn main() -> unit {\n" + with_one("Slist", "Slist { data: u32(7) }", """            match try_allocate_one<Slist>() {
                None => {
                    let e1 = loan_exclusive_read(d) { |z| destroy(p, z) };
                    deallocate(own, erase_slot<Slist>(e1));
                    finalize_domain(d);
                    unit
                },
                Some(g) => { let x = run(p, own, d, g); assert(x == u32(7)); unit },
            };""", ind="    ") + "\n}\n"
out("CVE-2026-125700", "nl", OKM, ok=P.replace("FREE", f("\n    ")))
out("CVE-2026-125700", "nl", PM, bad=BAD.replace("FREE1", f("\n    ")), alt=PALT.replace("FREE", f("\n            ")))

# 2026-3805：前の接続の中を指すpathを、次の要求が使う
C = """
struct conn {
    uint32_t path;
};

struct req {
    FIELD;
};

void setup(struct req *r, struct conn *c)
{
    r->path = TAKE;
}

uint32_t second(struct req *r, struct conn *old)
{
    setup(r, old);
    free(old);
    return USE;
}
"""
CM = """
int main(void)
{
    struct conn *c = malloc(sizeof *c);
    if (!c)
        return 0;
    c->path = 7;
    struct req r = {0};
    return second(&r, c) == 7 ? 0 : 1;
}
"""
okc = C.replace("FIELD", "uint32_t path").replace("TAKE", "c->path").replace("USE", "r->path")
out("CVE-2026-3805", "c", CM, ok=okc, bad=C.replace("FIELD", "const uint32_t *path").replace("TAKE", "&c->path").replace("USE", "*r->path"),
    alt=rep(okc, ("    setup(r, old);\n    free(old);\n    return r->path;\n", "    setup(r, old);\n    uint32_t path = r->path;\n    free(old);\n    return path;\n")))
P = """
struct Conn { path: u32 }
struct Req { path: u32 }

fn setup(r: ref<write,Req>, c: ptr<Conn>, s: ref<read,LifetimeDomain>) -> unit {
    let q = ref_from_ptr(read, c, s);
    store(r@path, read(q@path))
}

fn second(r: ref<write,Req>, old: ptr<Conn>, own: Allocation, life: LifetimeDomain) -> u32 {
    loan_read(life) { |s| setup(r, old, s) };
    let empty = loan_exclusive_read(life) { |z| destroy(old, z) };
    deallocate(own, erase_slot<Conn>(empty));
    finalize_domain(life);
    read(r@path)
}
"""
BAD = """
struct Conn { path: u32 }
struct Req { from: Option<ptr<Conn>> }

fn setup(r: ref<write,Req>, c: ptr<Conn>) -> unit {
    store(r@from, Option<ptr<Conn>>::Some(c))
}

fn second(r: ref<write,Req>, old: ptr<Conn>, own: Allocation, life: LifetimeDomain) -> u32 {
    setup(r, old);
    let empty = loan_exclusive_read(life) { |z| destroy(old, z) };
    deallocate(own, erase_slot<Conn>(empty));
    let x = match read(r@from) {
        None => { u32(0) },
        Some(c) => { loan_read(life) { |s| let q = ref_from_ptr(read, c, s); read(q@path) } },
    };
    finalize_domain(life);
    x
}
"""
PM = "fn main() -> unit {\n" + with_one("Conn", "Conn { path: u32(7) }", "            let r = Req { INIT };\n            let x = loan_write(r) { |w| second(w, p, own, d) };\n            assert(x == u32(7));", ind="    ") + "\n}\n"
out("CVE-2026-3805", "nl", PM.replace("INIT", "path: u32(0)"), ok=P,
    alt=rep(P, ("    let empty", "    let path = read(r@path);\n    let empty"), ("    finalize_domain(life);\n    read(r@path)", "    finalize_domain(life);\n    path")))
out("CVE-2026-3805", "nl", PM.replace("INIT", "from: Option<ptr<Conn>>::None"), bad=BAD)

# 2026-92388：失敗した経路で、差し替えた渡し先を元へ戻さない（コールバックは落とした）
C = """
struct sink {
    uint32_t n;
};

struct handle {
    struct sink *out;
};

uint32_t list(struct handle *h, struct sink *tmp, bool fail)
{
    struct sink *saved = h->out;
    h->out = tmp;
    if (fail) {
        RESTOREfree(tmp);
        return 1;
    }
    h->out = saved;
    free(tmp);
    return 0;
}

uint32_t next(const struct handle *h)
{
    return h->out ? h->out->n : 0;
}
"""
CM = """
int main(int argc, char **argv)
{
    struct sink *t = malloc(sizeof *t);
    (void)argv;
    if (!t)
        return 0;
    t->n = 7;
    struct handle h = {NULL};
    list(&h, t, argc > 0);
    return next(&h) == 0 ? 0 : 1;
}
"""
okc = C.replace("RESTORE", "h->out = saved;\n        ")
out("CVE-2026-92388", "c", CM, ok=okc, bad=C.replace("RESTORE", ""),
    alt=C.replace("    if (fail) {\n        RESTOREfree(tmp);\n        return 1;\n    }\n    h->out = saved;\n    free(tmp);\n    return 0;", "    uint32_t r = fail ? 1 : 0;\n    h->out = saved;\n    free(tmp);\n    return r;"))
P = """
struct Sink { n: u32 }
struct Handle { out: Option<ptr<Sink>> }

fn list(h: ref<write,Handle>, tmp: ptr<Sink>, own: Allocation, life: LifetimeDomain, fail: bool) -> LifetimeDomain {
    let saved = replace(h@out, Option<ptr<Sink>>::Some(tmp));
    if (fail) {
        RESTORElet empty = loan_exclusive_read(life) { |z| destroy(tmp, z) };
        deallocate(own, erase_slot<Sink>(empty));
        return life;
    } else { unit };
    store(h@out, saved);
    let empty = loan_exclusive_read(life) { |z| destroy(tmp, z) };
    deallocate(own, erase_slot<Sink>(empty));
    life
}

fn next(h: ref<read,Handle>, s: ref<read,LifetimeDomain>) -> u32 {
    match read(h@out) {
        None => { u32(0) },
        Some(p) => { let r = ref_from_ptr(read, p, s); read(r@n) },
    }
}
"""
PM = "fn main() -> unit {\n" + with_one("Sink", "Sink { n: u32(7) }", """            let h = Handle { out: Option<ptr<Sink>>::None };
            let d2 = loan_write(h) { |w| list(w, p, own, d, true) };
            let x = loan_read(d2) { |s| loan_read(h) { |r| next(r, s) } };
            assert(x == u32(0));
            finalize_domain(d2);""", ind="    ") + "\n}\n"
i, j = P.index("    if (fail) {"), P.index("\n}\n\nfn next")
ALT = P[:i] + "    store(h@out, saved);\n    let empty = loan_exclusive_read(life) { |z| destroy(tmp, z) };\n    deallocate(own, erase_slot<Sink>(empty));\n    life" + P[j:]
out("CVE-2026-92388", "nl", PM, ok=P.replace("RESTORE", "store(h@out, saved);\n        "), bad=P.replace("RESTORE", ""), alt=ALT)

# 2017-8818：struct の後ろに置く領域の大きさを間違える（Pankは型ごとの確保だけ）
C = """
struct conn {
    uint32_t id;
};

struct ssl {
    uint64_t a;
    uint64_t b;
};

struct both {
    struct conn conn;
    struct ssl ssl;
};

uint64_t make(uint64_t v)
{
    struct both *p = malloc(SIZE);
    if (!p)
        return v;
    p->conn.id = 1;
    p->ssl.b = v;
    uint64_t r = p->ssl.b;
    free(p);
    return r;
}
"""
CM = "int main(void)\n{\n    return make(7) == 7 ? 0 : 1;\n}\n"
out("CVE-2017-8818", "c", CM, ok=C.replace("SIZE", "sizeof(struct both)"), bad=C.replace("SIZE", "sizeof(struct conn) + sizeof(struct ssl)"), alt=C.replace("SIZE", "sizeof *p"))
P = """
struct Both { id: u32, a: u64, b: u64 }

fn make(v: u64) -> u64 {
    match try_allocate_one<Both>() {
        None => { v },
        Some(g) => {
            let OneBacking { allocation, raw } = g;
            let d = lifetime_domain();
            let p = loan_read(d) { |s| initialize(into_slot<Both>(raw), Both { id: u32(1), a: u64(0), b: v }, s) };
            let r = loan_read(d) { |s| let q = ref_from_ptr(read, p, s); read(q@b) };
            let empty = loan_exclusive_read(d) { |z| destroy(p, z) };
            deallocate(allocation, erase_slot<Both>(empty));
            finalize_domain(d);
            r
        },
    }
}
"""
PM = "fn main() -> unit { let x = make(u64(7)); assert(x == u64(7)); unit }\n"
# bad：小さい型で確保した場所を、大きい型として使う（大きさを数で書く形は無い）
out("CVE-2017-8818", "nl", PM, ok=P, bad=rep(P, ("struct Both {", "struct Small { id: u32, a: u64 }\nstruct Both {"), ("try_allocate_one<Both>", "try_allocate_one<Small>")),
    alt=rep(P, ("let p = loan_read(d) { |s| initialize(into_slot<Both>(raw)", "let slot = into_slot<Both>(raw);\n            let p = loan_read(d) { |s| initialize(slot")))
