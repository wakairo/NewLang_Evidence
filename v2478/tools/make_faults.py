"""変更後の4実装へ、CONTRACT.md の誤りと正しい別の書き方を1つずつ入れる。python3 -I make_faults.py ROOT OUT
OUT/pank/<実装>.<番号>.nl、OUT/c/<実装>.<番号>/{list.h,list.c,client.c | direct.c}"""
import pathlib, sys
R, O = map(pathlib.Path, sys.argv[1:])
def rep(t, *p):
    for x in p:
        a, b, *k = x; k = k[0] if k else 1
        assert t.count(a) == k, (t.count(a), k, a); t = t.replace(a, b)
    return t
rd = lambda p: (R / p).read_text()
def put(p, t): p = O / p; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(t)
def cdir(d, i, *p): put(f'c/direct.{i}/direct.c', rep(rd(f'c/{d}/direct.c'), *p))
def cfac(d, i, lib=(), cli=(), hdr=()):
    put(f'c/factored.{i}/list.h', rep(rd(f'c/{d}/list.h'), *hdr)); put(f'c/factored.{i}/list.c', rep(rd(f'c/{d}/list.c'), *lib)); put(f'c/factored.{i}/client.c', rep(rd(f'c/{d}/client.c'), *cli))
def pk(d, k, i, *p): put(f'pank/{k}.{i}.nl', rep(rd(f'pank/{d}/{k}.nl'), *p))
I = ' ' * 28
# ---------------- 変更1
UN = '    if (b->next)\n        b->next->prev = b->prev;\n    if (b->prev)\n        b->prev->next = b->next;\n'
PAY = '    b->payload = 5;\n'; SEEN = '    unsigned char seen = b->payload;\n'
FAIL = '    if (!c) {\n        free(b);\n        free(a);\n'; FAILB = FAIL.replace('        free(a);\n', '')
FB = '    free(b);\n    CHECK(a->next->payload == 3);\n'
cdir('ch1', '1a', (UN + PAY, PAY)); cdir('ch1', '1b', (UN + SEEN, SEEN)); cdir('ch1', '1c', (FB, FB.replace('    free(b);\n', '')))
cdir('ch1', '1d', (FB, '    free(b);\n' + FB)); cdir('ch1', '1e', (FB, '    free(b);\n    CHECK(b->payload == 5);\n    CHECK(a->next->payload == 3);\n'))
cdir('ch1', '1f', (FAIL, FAILB)); cdir('ch1', '1g', (UN, '    if (b->prev)\n        b->prev->next = b->next;\n', 2))
INS1 = '    b->next = c->next;\n    b->prev = c;\n    c->next = b;\n'
cdir('ch1', '1h', (INS1, INS1.replace('c', 'b'))); cdir('ch1', '1i', (PAY, ''))
EV = '    unsigned char seen = evict(b);\n'
RQ = '    unlink_node(e);\n    e->payload = payload;\n'
HALF = ('    join(e->prev, e->next);\n', '    if (e->prev)\n        e->prev->next = e->next;\n')
cfac('ch1', '1a', [(RQ, '    e->payload = payload;\n')]); cfac('ch1', '1b', cli=[(EV, SEEN)]); cfac('ch1', '1c', cli=[(FB, FB.replace('    free(b);\n', ''))])
cfac('ch1', '1d', cli=[(FB, '    free(b);\n' + FB)]); cfac('ch1', '1e', cli=[(FB, '    free(b);\n    CHECK(b->payload == 5);\n    CHECK(a->next->payload == 3);\n')])
cfac('ch1', '1f', cli=[(FAIL, FAILB)]); cfac('ch1', '1g', [HALF]); cfac('ch1', '1h', cli=[('requeue(b, c, 5)', 'requeue(b, b, 5)')]); cfac('ch1', '1i', [('    e->payload = payload;\n    insert', '    (void)payload;\n    insert')])
cfac('ch1', '1-ok1', [(RQ, '    e->payload = payload;\n    unlink_node(e);\n')]); cfac('ch1', '1-ok2', cli=[('requeue(b, c, 5)', 'requeue(b, b->next, 5)')])
cfac('ch1', '1-ok3', [(RQ, '    if (e->payload == payload)\n        return;\n' + RQ)])
# Pank
free = lambda x: f'{I}let vacant_{x} = loan_exclusive_read(life) {{ |ending| destroy({x}, ending) }};\n{I}let full_{x} = erase_slot<Node>(vacant_{x});\n{I}deallocate(allocation_{x}, full_{x});\n'
FIN = f'{I}finalize_domain(life);\n'
def tail_free(t, x):  # Some(grant_c) の腕の側
    j = t.index('Some(grant_c)'); return j + t[j:].index(free(x))
def in_c(t, a, b):
    j = t.index('Some(grant_c)'); assert t[j:].count(a) == 1, (t[j:].count(a), a); return t[:j] + t[j:].replace(a, b)
def in_fail(t, a, b):
    j = t.index('Some(grant_c)'); i = t.rindex('None =>', 0, j); assert t[i:j].count(a) == 1, (t[i:j].count(a), a); return t[:i] + t[i:j].replace(a, b) + t[j:]
fr = free('b'); FA = free('a')
READB = I + 'let again = loan_read(life) { |s| let r = ref_from_ptr(read, b, s); read(r@payload) };\n' + I + 'assert(again == u8(V));\n'
def shared(d, k, n, v, order):
    t = rd(f'pank/{d}/{k}.nl')
    leak, dbl, uaf, fail = order
    if leak: put(f'pank/{k}.{leak}.nl', in_c(t, fr, ''))
    twice = fr + fr.replace('vacant_b', 'vacant_b2').replace('full_b', 'full_b2')
    if dbl: put(f'pank/{k}.{dbl}.nl', in_c(t, fr, twice))
    put(f'pank/{k}.{uaf}.nl', in_c(t, fr, fr + READB.replace('V', v)))
    put(f'pank/{k}.{fail}.nl', in_fail(t, FA, ''))
for k in ('direct', 'fn'): shared('ch1', k, 1, '5', ('1c', '1d', '1e', '1f'))
pk('ch1', 'fn', '1a', ('payload: u8, s: ref<read,LifetimeDomain>) -> unit {\n    remque(e, s);\n', 'payload: u8, s: ref<read,LifetimeDomain>) -> unit {\n'))
RDB = 'let seen = loan_read(life) { |s| let r = ref_from_ptr(read, b, s); read(r@payload) };'
pk('ch1', 'fn', '1b', ('let seen = loan_read(life) { |s| evict(b, s) };', RDB))
f1 = rd('pank/ch1/fn.nl'); i = f1.index('    match next {'); j = f1.index('    match prev {', i); HN = f1[i:j]
pk('ch1', 'fn', '1g', (HN, '')); pk('ch1', 'fn', '1h', ('Some(c), u8(5)', 'Some(b), u8(5)')); pk('ch1', 'fn', '1i', ('    let w = ref_from_ptr(write, e, s);\n    store(w@payload, payload);\n    insque', '    insque'))
RQP = '    remque(e, s);\n    let w = ref_from_ptr(write, e, s);\n    store(w@payload, payload);\n'
pk('ch1', 'fn', '1-ok1', (RQP, '    let w = ref_from_ptr(write, e, s);\n    store(w@payload, payload);\n    remque(e, s);\n'))
RC = '|s| requeue(b, Option<ptr<Node>>::Some(c), u8(5), s) }'
pk('ch1', 'fn', '1-ok2', (RC, '|s| let r = ref_from_ptr(read, b, s); requeue(b, read(r@next), u8(5), s) }'))
pk('ch1', 'fn', '1-ok3', (RQP + '    insque(e, pred, s)\n', '    let r = ref_from_ptr(read, e, s);\n    if (read(r@payload) == payload) {\n        unit\n    } else {\n    ' + RQP.replace('\n    ', '\n        ') + '        insque(e, pred, s)\n    }\n'))
d1 = rd('pank/ch1/direct.nl'); d2 = rd('pank/ch2/direct.nl')
def body(t, start, end, frm=0): i = t.index(start, frm); return t[i:t.index(end, i) + len(end)]
CL = f'\n{I}}};\n'
i0 = d1.index('Some(grant_c)'); U1 = body(d1, f'{I}loan_read(life) {{ |s|\n{I}    let r = ref_from_ptr(read, b, s);\n', CL, i0)
SE = body(d1, f'{I}let seen = loan_read', CL)
ONLYP = f'{I}loan_read(life) {{ |s|\n{I}    let we = ref_from_ptr(write, b, s);\n{I}    store(we@payload, u8(5))\n{I}}};\n'
pk('ch1', 'direct', '1a', (U1, ONLYP)); pk('ch1', 'direct', '1b', (SE, f'{I}{RDB}\n'))
HND = body(d1, f'{I}    match next {{', f'\n{I}    }};\n')
pk('ch1', 'direct', '1g', (HND, '', 2))
wp = f'let wp = ref_from_ptr(write, c, s);\n{I}    let we = ref_from_ptr(write, b, s);\n{I}    store(we@next, read(wp@next));\n{I}    store(we@prev, Option<ptr<Node>>::Some(c));'
pk('ch1', 'direct', '1h', (wp, wp.replace('write, c', 'write, b').replace('Some(c)', 'Some(b)')))
pk('ch1', 'direct', '1i', (f'{I}    let we = ref_from_ptr(write, b, s);\n{I}    store(we@payload, u8(5))\n', f'{I}    unit\n'))
# ---------------- 変更2
FB2 = '    free(b);\n    CHECK(seen == 2);\n'
cdir('ch2', '2a', (FB2, FB2 + '    free(b);\n')); cdir('ch2', '2b', (SEEN + '    free(b);\n', '    free(b);\n' + SEEN)); cdir('ch2', '2c', (FB2, '    CHECK(seen == 2);\n'))
cdir('ch2', '2d', (UN + SEEN + '    free(b);\n', SEEN + '    free(b);\n' + UN)); cdir('ch2', '2e', (UN, '    if (b->prev)\n        b->prev->next = b->next;\n'))
cdir('ch2', '2f', (FB2, FB2 + '    CHECK(b->payload == 2);\n')); cdir('ch2', '2g', (FAIL, FAILB)); cdir('ch2', '2h', (UN, '')); cdir('ch2', '2i', (SEEN, '    unsigned char seen = 0;\n'))
cdir('ch2', '2j', (UN + SEEN + '    free(b);\n', (UN + SEEN).replace('b->', 'c->') + '    free(c);\n'))
CS = '    CHECK(seen == 2);\n'; RM = '    join(e->prev, e->next);\n    free(e);\n'
EVL = '    unsigned char payload = e->payload;\n    remove_node(e);\n    return payload;\n'
cfac('ch2', '2a', cli=[(CS, CS + '    free(b);\n')]); cfac('ch2', '2b', [(EVL, '    remove_node(e);\n    return e->payload;\n')]); cfac('ch2', '2c', [(RM, '    join(e->prev, e->next);\n')])
cfac('ch2', '2d', [(RM, '    free(e);\n    join(e->prev, e->next);\n')]); cfac('ch2', '2e', [HALF]); cfac('ch2', '2f', cli=[(CS, CS + '    CHECK(b->payload == 2);\n')])
cfac('ch2', '2g', cli=[(FAIL, FAILB)]); cfac('ch2', '2h', [(RM, '    free(e);\n')]); cfac('ch2', '2i', [(EVL, '    remove_node(e);\n    return 0;\n')]); cfac('ch2', '2j', cli=[('evict(b)', 'evict(c)')])
cfac('ch2', '2-ok1', [('void remove_node(Node *e)\n{\n' + RM + '}\n', 'static void detach(Node *e)\n{\n    join(e->prev, e->next);\n}\n\nvoid remove_node(Node *e)\n{\n    detach(e);\n    free(e);\n}\n'), ('    remove_node(e);\n    return payload;\n', '    detach(e);\n    free(e);\n    return payload;\n')])
cfac('ch2', '2-ok2', [('void remove_node(Node *e)\n{\n' + RM, 'unsigned char remove_node(Node *e)\n{\n    unsigned char payload = e->payload;\n' + RM + '    return payload;\n'), (EVL, '    return remove_node(e);\n')], hdr=[('void remove_node', 'unsigned char remove_node')])
shared('ch2', 'direct', 2, '2', (None, None, '2f', '2g'))
AS = f'{I}assert(seen == u8(2));\n'; S2 = body(d2, f'{I}let seen = loan_read', CL)
again = fr.replace('vacant_b', 'vacant_b2').replace('full_b', 'full_b2')
NOREAD = S2.replace('let seen = ', '').replace(f'    }};\n{I}    read(r@payload)\n', '    }\n'); assert NOREAD != S2 and 'payload' not in NOREAD
pk('ch2', 'direct', '2a', (AS, AS + again)); pk('ch2', 'direct', '2b', (S2 + fr, NOREAD + fr + f'{I}{RDB}\n')); pk('ch2', 'direct', '2c', (S2 + fr, S2))
pk('ch2', 'direct', '2d', (S2 + fr, f'{I}{RDB}\n' + fr + NOREAD)); pk('ch2', 'direct', '2e', (HND, '')); pk('ch2', 'direct', '2h', (S2, f'{I}{RDB}\n')); pk('ch2', 'direct', '2i', (S2, NOREAD + f'{I}let seen = u8(0);\n'))
pk('ch2', 'direct', '2j', (S2 + fr, S2.replace('read, b, s', 'read, c, s') + fr.replace('_b', '_c').replace('destroy(b', 'destroy(c').replace('vacant_c', 'vacant_c1').replace('full_c', 'full_c1')))
