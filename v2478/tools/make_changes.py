"""初期実装へ変更1・2を別々に加える。python3 -I make_changes.py ROOT  (ROOT/c/base, ROOT/pank/base を読む)"""
import pathlib, sys
R = pathlib.Path(sys.argv[1])
def rep(t, *pairs):
    for a, b in pairs:
        assert t.count(a) == 1, (t.count(a), a)
        t = t.replace(a, b)
    return t
def ind(t, n): return ''.join((' ' * n + l if l.strip() else l) for l in t.splitlines(True))
def put(p, t): p = R / p; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(t)
C = lambda n: (R / 'c/base' / n).read_text()
P = lambda n: (R / 'pank/base' / n).read_text()

# ---- C 変更1
put('c/ch1/list.h', rep(C('list.h'), ('#endif\n', '''/* Moves e, already in the list, after pred and updates its payload. pred != e. */
void requeue(Node *e, Node *pred, unsigned char payload);
#endif
''')))
put('c/ch1/list.c', C('list.c') + '''
void requeue(Node *e, Node *pred, unsigned char payload)
{
    unlink_node(e);
    e->payload = payload;
    insert_after(e, pred);
}
''')
MOVED = '''    CHECK(a->next->payload == 3);
    CHECK(c->next->payload == 5);
    CHECK(b->prev->payload == 3);
    CHECK(c->prev->payload == 1);
    CHECK((b->next ? b->next->payload : 0) == 0);
'''
END = '''    CHECK(a->next->payload == 3);
    CHECK(c->prev->payload == 1);
    free(c);
'''
END1 = END.replace('    free(c);\n', '    CHECK((c->next ? c->next->payload : 0) == 0);\n    free(c);\n')
put('c/ch1/client.c', rep(C('client.c'), ('    unsigned char seen = evict(b);\n    CHECK(seen == 2);\n', '    requeue(b, c, 5);\n' + MOVED + '    unsigned char seen = evict(b);\n    CHECK(seen == 5);\n'), (END, END1)))
UNL = '''    if (b->next)
        b->next->prev = b->prev;
    if (b->prev)
        b->prev->next = b->next;
'''
put('c/ch1/direct.c', rep(C('direct.c'), (UNL, UNL + '''    b->payload = 5;
    b->next = c->next;
    b->prev = c;
    c->next = b;
    if (b->next)
        b->next->prev = b;
''' + MOVED + UNL), ('seen == 2', 'seen == 5'), (END, END1)))

# ---- C 変更2
put('c/ch2/list.h', rep(C('list.h'), ('/* Joins e\'s neighbours. e keeps its own links and stays allocated. */\nvoid unlink_node', '/* Joins e\'s neighbours and frees e. */\nvoid remove_node'),
    ('/* Unlinks e and returns its payload. The caller still frees e. */', '/* Removes and frees e. Returns its payload. */')))
put('c/ch2/list.c', rep(C('list.c'), ('void unlink_node(Node *e)\n{\n    join(e->prev, e->next);\n', 'void remove_node(Node *e)\n{\n    join(e->prev, e->next);\n    free(e);\n'),
    ('    unlink_node(e);\n    return e->payload;\n', '    unsigned char payload = e->payload;\n    remove_node(e);\n    return payload;\n')))
put('c/ch2/client.c', rep(C('client.c'), ('    CHECK(seen == 2);\n    free(b);\n', '    CHECK(seen == 2);\n')))
put('c/ch2/direct.c', rep(C('direct.c'), ('    unsigned char seen = b->payload;\n    CHECK(seen == 2);\n    free(b);\n', '    unsigned char seen = b->payload;\n    free(b);\n    CHECK(seen == 2);\n')))

# ---- Pank 変更1
fn, di = P('fn.nl'), P('direct.nl')
def block(t, start, end):
    i = t.index(start); i = t.rindex('\n', 0, i) + 1; j = t.index(end, i) + len(end) + 1
    return t[i:j]
def deind(b): n = len(b) - len(b.lstrip(' ')); return ''.join(l[n:] for l in b.splitlines(True))
def chk_fn(name, e, d, v): return f'let {name} = loan_read(life) {{ |s| {d}_payload({e}, s) }};\nassert({name} == u8({v}));\n'
AC_D = deind(block(di, 'let ac = loan_read', 'assert(ac == u8(3));'))
def chk_di(name, e, d, v): return rep(AC_D, ('let ac =', f'let {name} ='), ('read, a, s', f'read, {e}, s'), ('r@next', f'r@{d}'), ('assert(ac == u8(3))', f'assert({name} == u8({v}))'))
def moved(chk): return chk('ac1', 'a', 'next', 3) + chk('cb1', 'c', 'next', 5) + chk('bc1', 'b', 'prev', 3) + chk('ca1', 'c', 'prev', 1) + chk('bn1', 'b', 'next', 0)
SEEN_F = 'let seen = loan_read(life) { |s| evict(b, s) };\n'
FREE_C = 'let vacant_c = loan_exclusive_read(life)'
fn1 = rep(fn, ('fn next_payload', '''fn requeue(e: ptr<Node>, pred: Option<ptr<Node>>, payload: u8, s: ref<read,LifetimeDomain>) -> unit {
    remque(e, s);
    let w = ref_from_ptr(write, e, s);
    store(w@payload, payload);
    insque(e, pred, s)
}

fn next_payload'''),
    (ind(SEEN_F, 28 - 0) if ind(SEEN_F, 28) in fn else None, ind('loan_read(life) { |s| requeue(b, Option<ptr<Node>>::Some(c), u8(5), s) };\n' + moved(chk_fn) + SEEN_F, 28)),
    ('seen == u8(2)', 'seen == u8(5)'),
    (ind(FREE_C, 28), ind(chk_fn('cn', 'c', 'next', 0) + FREE_C, 28)))
put('pank/ch1/fn.nl', fn1)
SEEN_D = deind(block(di, 'let seen = loan_read', '\n' + ' ' * 28 + '};'))
UNL_D = rep(SEEN_D, ('let seen = ', ''), ('    read(r@payload)\n', '    let we = ref_from_ptr(write, b, s);\n    store(we@payload, u8(5))\n'))
INS_B = deind(block(di, 'let wp = ref_from_ptr(write, a, s);\n' + ' ' * 32 + 'let we = ref_from_ptr(write, b, s);', '\n' + ' ' * 28 + '};'))
INS_B = 'loan_read(life) { |s|\n' + ind(INS_B.rstrip() + '\n', 4) + '};\n'
INS_BC = rep(INS_B, ('write, a, s', 'write, c, s'), ('Some(a)', 'Some(c)'))
put('pank/ch1/direct.nl', rep(di, (ind(SEEN_D, 28), ind(UNL_D + INS_BC + moved(chk_di) + SEEN_D, 28)), ('seen == u8(2)', 'seen == u8(5)'),
    (ind(FREE_C, 28), ind(chk_di('cn', 'c', 'next', 0) + FREE_C, 28))))

# ---- Pank 変更2
FREE_B = block(fn, 'let full_b = erase_slot<Node>(vacant_b);\n' + ' ' * 28 + 'deallocate', 'deallocate(allocation_b, full_b);')
fb = 'let vacant_b = loan_exclusive_read(life) { |ending| destroy(b, ending) };\nlet full_b = erase_slot<Node>(vacant_b);\ndeallocate(allocation_b, full_b);\n'
AS2 = 'assert(seen == u8(2));\n'
put('pank/ch2/direct.nl', rep(di, (ind(AS2 + fb, 28), ind(fb + AS2, 28))))
REL = '''    let vacant = loan_exclusive_read(life) { |ending| destroy(e, ending) };
    let full = erase_slot<Node>(vacant);
    deallocate(owner, full);
    life
}
'''
i = fn.index('fn remque'); j = fn.index('fn evict'); body = fn[fn.index('\n', i) + 1:j].rstrip()[:-1].rstrip('\n')
REM = 'fn remque(e: ptr<Node>, owner: Allocation, life: LifetimeDomain) -> LifetimeDomain {\n    loan_read(life) { |s|\n' + ind(body, 4) + '\n    };\n' + REL
k = fn.index('fn next_payload'); old = fn[i:k]
EV = '''fn evict(e: ptr<Node>, owner: Allocation, life: LifetimeDomain) -> Evicted {
    let seen = loan_read(life) { |s| let r = ref_from_ptr(read, e, s); read(r@payload) };
    let after = remque(e, owner, life);
    Evicted { life: after, seen: seen }
}
'''
ST = 'struct Node { next: Option<ptr<Node>>, prev: Option<ptr<Node>>, payload: u8 }\n'
CL = ind(SEEN_F + AS2 + fb, 28)
put('pank/ch2/fn_va.nl', rep(fn, (ST, ST + 'struct Evicted { life: LifetimeDomain, seen: u8 }\n'), (old, REM + '\n' + EV + '\n'),
    (CL, ind('let Evicted { life, seen } = evict(b, allocation_b, life);\n' + AS2, 28))))
EVB = 'fn evict(e: ptr<Node>, owner: Allocation, life: LifetimeDomain) -> LifetimeDomain {\n    remque(e, owner, life)\n}\n'
put('pank/ch2/fn_vb.nl', rep(fn, (old, REM + '\n' + EVB + '\n'),
    (CL, ind('let seen = loan_read(life) { |s| let r = ref_from_ptr(read, b, s); read(r@payload) };\nlet life = evict(b, allocation_b, life);\n' + AS2, 28))))
RELC = '''fn release(e: ptr<Node>, owner: Allocation, ending: exclusive ref<read,LifetimeDomain>) -> unit {
    let vacant = destroy(e, ending);
    let full = erase_slot<Node>(vacant);
    deallocate(owner, full)
}

'''
put('pank/ch2/fn_vc.nl', rep(fn, ('fn next_payload', RELC + 'fn next_payload'),
    (CL, ind(SEEN_F + 'loan_exclusive_read(life) { |ending| release(b, allocation_b, ending) };\n' + AS2, 28))))
