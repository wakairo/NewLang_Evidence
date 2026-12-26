#!/usr/bin/env python3
"""memo.py TREE: a throwaway cache of the answers of src/linear_facts.c (#2545). A trial for advice, never for main.

TREE is a copy of the compiler (main 3ec29202) that b2534/instrument.py has already changed. The built newlangc reads
  NLC=L|Q|F|R   the life of a cache: one NLIntegerLinear, one outermost question, one check of a body, the whole run
  NLC_MIN=n     only searches of at least n combinations are kept
  NLC_CAP=n     bytes of one cache; when it is full everything in it is thrown away and it starts again
  NLC_VERIFY=1  a hit searches again and counts wrong answers (the search decides)
  NLC_DROP=bits leaves something out of the key, to see what notices it:
     1 the type maximum of each atom    2 the constant of the goal    4 the kind of the search
     8 the constants of the facts      16 the content: a 12-bit hash decides    32 the atoms    64 the last fact
     128 list addresses stay known after the cells are freed    256 the factors    512 the order of the facts"""
import re, sys
from pathlib import Path
S = Path(sys.argv[1]) / 'src'

p = S / 'nlm.h'; s = p.read_text()
p.write_text(s.replace('extern NLM nlm;', '''extern NLM nlm;
typedef struct {
    int scope, verify, drop; /* scope: 0 none, 1 L, 2 Q, 3 F, 4 R */
    uint64_t min, cap, bytes, peak, one_peak, lookups, hits, wrong, wrong_true, stored, resets, ticks, nodes, caches;
    int question;
} NLC;
extern NLC nlc;
void nlc_push(int scope);
void nlc_pop(int scope);
void nlc_cells_freed(void);'''))

p = S / 'linear_facts.c'; s = p.read_text()
a = s.index('static uint64_t nlm_begin(void)')
b = s.index('/* 0 and 1 are answers of an earlier search')
s = s[:b] + s[a:]; a = b
s = s[:a] + r'''
NLC nlc;
typedef struct { NLWide factor; uint64_t top, atom; } CTerm;
typedef struct { NLWide constant; uint64_t hash, next; uint32_t count, zero; uint64_t zero2; CTerm terms[]; } CNode;
typedef struct { uint64_t list, goal; uint32_t kind, answer; } CEntry; /* goal 0: empty */
typedef struct Cache {
    struct Cache *outer;
    unsigned char *arena; size_t used, cap;
    uint64_t *index; size_t nodes, room;
    CEntry *entries; size_t count, eroom;
} Cache;
static Cache *cache;
static struct { const void *facts; const Cache *in; uint64_t id, age; } known_lists[4096];
static uint64_t age = 1;
enum { NONE = 0, EMPTY_LIST = 1, GOAL = 2 }; /* arena offsets start at 16 */
static size_t c_bytes(const Cache *c) { return c->cap + c->room * sizeof(*c->index) + c->eroom * sizeof(CEntry); }
static void c_resized(size_t was, size_t now)
{
    nlc.bytes += now; nlc.bytes -= was;
    if (nlc.bytes > nlc.peak) nlc.peak = nlc.bytes;
    if (now > nlc.one_peak) nlc.one_peak = now;
}
static void c_clear(Cache *c)
{
    const size_t was = c_bytes(c);
    free(c->arena); free(c->index); free(c->entries);
    *c = (Cache){.outer = c->outer};
    c_resized(was, 0);
    ++age;
}
void nlc_push(int scope)
{
    if (nlc.scope != scope) return;
    Cache *const c = calloc(1, sizeof(*c));
    c->outer = cache; cache = c; ++nlc.caches;
}
void nlc_pop(int scope)
{
    if (nlc.scope != scope) return;
    Cache *const c = cache;
    c_clear(c); cache = c->outer; free(c);
}
void nlc_cells_freed(void) { if (!(nlc.drop & 128)) ++age; }
static CNode *c_node(const Cache *c, uint64_t id) { return (CNode *)(c->arena + id); }
static size_t c_size(uint32_t count) { return sizeof(CNode) + count * sizeof(CTerm); }
static void c_make(CNode *n, const NLLinearForm *f, const Search *s, uint64_t next)
{
    const bool goal = next == GOAL;
    memset(n, 0, c_size((uint32_t)f->count));
    n->constant = nlc.drop & (goal ? 2 : 8) ? 0 : f->constant;
    n->next = next;
    n->count = (uint32_t)f->count;
    uint64_t h = nlm_mix(nlm_mix(nlm_mix(next, (uint64_t)n->constant), (uint64_t)(n->constant >> 64)), f->count);
    for (size_t i = 0; i < f->count; ++i) {
        CTerm *const t = &n->terms[i];
        t->atom = nlc.drop & 32 ? 0 : f->terms[i].atom;
        t->factor = nlc.drop & 256 ? 0 : f->terms[i].factor;
        t->top = nlc.drop & 1 ? 0 : (uint64_t)s->maximum(s->atoms, f->terms[i].atom);
        h = nlm_mix(nlm_mix(nlm_mix(h, t->atom), (uint64_t)t->factor), t->top);
    }
    n->hash = nlc.drop & 16 ? h & 4095 : h;
}
static uint64_t c_find(const Cache *c, const CNode *n)
{
    if (!c->room) return NONE;
    for (size_t k = (n->hash ^ n->hash >> 32) & (c->room - 1); c->index[k]; k = (k + 1) & (c->room - 1)) {
        const CNode *const m = c_node(c, c->index[k]);
        if (nlc.drop & 16 ? m->hash == n->hash : m->count == n->count && !memcmp(m, n, c_size(n->count)))
            return c->index[k];
    }
    return NONE;
}
static uint64_t c_add(Cache *c, const CNode *n)
{
    const uint64_t found = c_find(c, n);
    if (found) return found;
    const size_t was = c_bytes(c), size = c_size(n->count);
    if ((c->nodes + 1) * 2 > c->room) {
        const size_t room = c->room ? c->room * 2 : 64;
        uint64_t *const index = calloc(room, sizeof(*index));
        for (size_t i = 0; i < c->room; ++i)
            if (c->index[i]) {
                const uint64_t h = c_node(c, c->index[i])->hash;
                size_t k = (h ^ h >> 32) & (room - 1);
                while (index[k]) k = (k + 1) & (room - 1);
                index[k] = c->index[i];
            }
        free(c->index); c->index = index; c->room = room;
    }
    if (!c->used) c->used = 16;
    if (c->used + size > c->cap) {
        size_t cap = c->cap ? c->cap * 2 : 4096;
        while (cap < c->used + size) cap *= 2;
        c->arena = realloc(c->arena, cap); c->cap = cap;
    }
    memcpy(c->arena + c->used, n, size);
    size_t k = (n->hash ^ n->hash >> 32) & (c->room - 1);
    while (c->index[k]) k = (k + 1) & (c->room - 1);
    c->index[k] = c->used;
    ++c->nodes; ++nlc.nodes;
    c->used += size;
    c_resized(was, c_bytes(c));
    return c->index[k];
}
static uint64_t c_list(Cache *c, const Search *s, bool add)
{
    static const NLLinearFact **stack; static size_t room;
    size_t n = 0;
    uint64_t id = EMPTY_LIST;
    for (const NLLinearFact *f = s->facts; f; f = f->next) {
        const size_t k = ((uintptr_t)f >> 4) % 4096;
        if (known_lists[k].facts == f && known_lists[k].in == c && known_lists[k].age == age) {
            id = known_lists[k].id;
            break;
        }
        if (f->unequal) continue; /* no search reads it */
        if (n == room) stack = realloc(stack, (room = room ? room * 2 : 256) * sizeof(*stack));
        stack[n++] = f;
    }
    if (nlc.drop & 512 && id == EMPTY_LIST) { /* by content, so any order gives one key */
        for (size_t i = 1; i < n; ++i)
            for (size_t j = i; j && memcmp(&stack[j - 1]->form, &stack[j]->form, sizeof(NLLinearForm)) < 0; --j) {
                const NLLinearFact *const t = stack[j]; stack[j] = stack[j - 1]; stack[j - 1] = t;
            }
    }
    union { CNode node; unsigned char room[sizeof(CNode) + NL_LINEAR_TERMS * sizeof(CTerm)]; } u;
    if (nlc.drop & 64 && n && id == EMPTY_LIST) --n;
    while (n) {
        const NLLinearFact *const f = stack[--n];
        c_make(&u.node, &f->form, s, id);
        id = add ? c_add(c, &u.node) : c_find(c, &u.node);
        if (!id) return NONE;
        if (nlc.drop & 512) continue;
        const size_t k = ((uintptr_t)f >> 4) % 4096;
        known_lists[k].facts = f; known_lists[k].in = c; known_lists[k].id = id; known_lists[k].age = age;
    }
    return id;
}
static CEntry *c_entry(Cache *c, uint64_t list, uint64_t goal, uint32_t kind)
{
    if (!c->eroom) return NULL;
    size_t k = nlm_mix(nlm_mix(list, goal), kind) >> 20 & (c->eroom - 1);
    while (c->entries[k].goal && (c->entries[k].list != list || c->entries[k].goal != goal || c->entries[k].kind != kind))
        k = (k + 1) & (c->eroom - 1);
    return &c->entries[k];
}
static uint64_t c_goal(Cache *c, const Search *s, const NLLinearForm *goal, bool add)
{
    static const NLLinearForm none = {.constant = -77};
    union { CNode node; unsigned char room[sizeof(CNode) + NL_LINEAR_TERMS * sizeof(CTerm)]; } u;
    c_make(&u.node, goal ? goal : &none, s, GOAL);
    return add ? c_add(c, &u.node) : c_find(c, &u.node);
}
static uint32_t c_kind(const Search *s, const NLLinearForm *goal) { return nlc.drop & 4 ? 0 : !goal ? 2 : s->used ? 1 : 0; }
static int nlc_get(const Search *s, const NLLinearForm *goal)
{
    if (!nlc.scope || !cache) return 2;
    const uint64_t t = __rdtsc();
    int answer = 2;
    ++nlc.lookups;
    if (cache->count) {
        const uint64_t g = c_goal(cache, s, goal, false), l = g ? c_list(cache, s, false) : NONE;
        const CEntry *const e = l ? c_entry(cache, l, g, c_kind(s, goal)) : NULL;
        if (e && e->goal) answer = (int)e->answer, ++nlc.hits;
    }
    nlc.ticks += __rdtsc() - t;
    return answer;
}
static void nlc_put(const Search *s, const NLLinearForm *goal, bool found)
{
    if (!nlc.scope || !cache || s->combinations < nlc.min) return;
    const uint64_t t = __rdtsc();
    Cache *const c = cache;
    size_t length = 1;
    for (const NLLinearFact *f = s->facts; f; f = f->next) ++length;
    const size_t need = length * c_size(NL_LINEAR_TERMS);
    if (nlc.cap && (c->used + need) * 2 + c->room * 16 + (c->count + 1) * 4 * sizeof(CEntry) > nlc.cap) { c_clear(c); ++nlc.resets; }
    if (!nlc.cap || need * 2 < nlc.cap) {
        const uint64_t g = c_goal(c, s, goal, true), l = c_list(c, s, true);
        if ((c->count + 1) * 2 > c->eroom) {
            const size_t was = c_bytes(c), old = c->eroom;
            CEntry *const entries = c->entries;
            c->eroom = old ? old * 2 : 64;
            c->entries = calloc(c->eroom, sizeof(CEntry));
            for (size_t i = 0; i < old; ++i)
                if (entries[i].goal) *c_entry(c, entries[i].list, entries[i].goal, entries[i].kind) = entries[i];
            free(entries);
            c_resized(was, c_bytes(c));
        }
        CEntry *const e = c_entry(c, l, g, c_kind(s, goal));
        if (!e->goal) ++c->count, ++nlc.stored, *e = (CEntry){l, g, c_kind(s, goal), found};
    }
    nlc.ticks += __rdtsc() - t;
}
''' + s[a:]
# before each search: a kept answer; after it: keep the answer
n = s.count('    const int earlier = nlm_earlier('); assert n == 3
for goal in ('goal', 'NULL'):
    s = s.replace(f'''    const int earlier = nlm_earlier(&search, {goal});
    if (earlier < 2)
        return earlier;
''', f'''    const int earlier = nlc_get(&search, {goal});
    if (earlier < 2 && !nlc.verify)
        return earlier;
''').replace(f'    nlm_end(&search, {goal}, found, t);\n', f'''    nlm_end(&search, {goal}, found, t);
    if (earlier < 2) {{
        nlc.wrong += earlier != found;
        nlc.wrong_true += earlier && !found;
    }} else
        nlc_put(&search, {goal}, found);
''')
s = s.replace('''    fprintf(o, "\\"total\\":''', '''#define M(x) fprintf(o, "\\"c_%s\\":%llu,", #x, (unsigned long long)nlc.x)
    M(peak); M(one_peak); M(lookups); M(hits); M(wrong); M(wrong_true); M(stored); M(resets); M(ticks); M(nodes); M(caches);
    fprintf(o, "\\"total\\":''')
s = s.replace('''    if (nlm.on)
        atexit(nlm_print);''', '''    const char *const life = getenv("NLC");
    nlc.scope = !life ? 0 : *life == 'L' ? 1 : *life == 'Q' ? 2 : *life == 'F' ? 3 : 4;
    nlc.min = getenv("NLC_MIN") ? strtoull(getenv("NLC_MIN"), NULL, 10) : 0;
    nlc.cap = getenv("NLC_CAP") ? strtoull(getenv("NLC_CAP"), NULL, 10) : 0;
    nlc.verify = getenv("NLC_VERIFY") != NULL;
    nlc.drop = getenv("NLC_DROP") ? atoi(getenv("NLC_DROP")) : 0;
    nlc_push(3);
    nlc_push(4);
    if (nlm.on)
        atexit(nlm_print);''')
p.write_text(s)

p = S / 'integer_guard.c'; s = p.read_text()
def one(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
one('''        ++nlm.inquiries;
''', '''        ++nlm.inquiries;
        nlc_push(1);
        if (!nlc.question++)
            nlc_push(2);
''')
one('''        while (l.cells) {
            LinearCell *const cell = l.cells;''', '''        if (!--nlc.question)
            nlc_pop(2);
        nlc_pop(1);
        nlc_cells_freed();
        while (l.cells) {
            LinearCell *const cell = l.cells;''')
p.write_text(s)

p = S / 'semantic_check.c'; s = p.read_text()
for name in ('run_body', 'check_definition_path'):
    m = re.search(r'\nstatic (\w+) ' + name + r'\(([^;{)]*)\)\n\{', s); e = s.index('\n}\n', m.end()) + 3
    names = ', '.join(re.findall(r'(\w+)\s*(?:,|$)', m[2]))
    s = s[:m.start()] + s[m.start():e].replace(f'{name}(', f'nlc_{name}(', 1) + f'''static {m[1]} {name}({m[2]})
{{
    nlc_push(3);
    const {m[1]} result = nlc_{name}({names});
    nlc_pop(3);
    return result;
}}
''' + s[e:]
p.write_text(s)
