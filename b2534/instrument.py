#!/usr/bin/env python3
"""instrument.py TREE: count the work of CHECK (#2534). Measurement only, never for main.

TREE is a copy of the compiler at main 926f45df. With NLM=1 the built newlangc writes one JSON line to
the file named by NLM_OUT when it exits. With NLM=2 it also recognizes searches with the same input (the facts, the goal and the
limits of the types, in the same order), and with NLM=3 it gives their first answer instead of searching again
(WHAT-IF only: a 64-bit hash stands for the input)."""
import re, sys
from pathlib import Path
S = Path(sys.argv[1]) / 'src'

(S / 'nlm.h').write_text(r'''#ifndef NLM_H
#define NLM_H
#include <stddef.h>
#include <stdint.h>
#include <x86intrin.h>
enum { NLM_JOIN, NLM_ASK, NLM_STRICT, NLM_CONTRA, NLM_KINDS };
typedef struct {
    int on, kind, loop; /* who searches now; whether for the relations of a loop */
    uint64_t t0, states_limit; /* NLM_LIMIT: WHAT-IF only */
    /* [loop][kind] */
    uint64_t searches[2][NLM_KINDS], states[2][NLM_KINDS], ticks[2][NLM_KINDS];
    uint64_t failed[2][NLM_KINDS], failed_states[2][NLM_KINDS], limit[2][NLM_KINDS];
    uint64_t again[2][NLM_KINDS], again_states[2][NLM_KINDS];
    uint64_t facts[2][NLM_KINDS]; /* sum of the lengths of the fact lists */
    uint64_t most_found[2][NLM_KINDS]; /* the most states of a search that found a proof */
    uint64_t found_over[2][NLM_KINDS]; /* proofs after more than 1000 states */
    uint64_t largest_facts, largest_states, memo_ticks, memo_hits, differ;
    uint64_t inquiries, inquiry_depth, inquiry_ticks, joins, join_pairs, cells, definitions;
    uint64_t find, questions, entry_trials, prove, refused, most_trials;
    uint64_t passes, bodies, definition_bodies, nodes;
    uint64_t clones, clone_bytes, clone_ticks, clone_depth;
    uint64_t seals, seal_bytes, compares, compare_bytes, node_bytes, seal_ticks, seal_depth;
    uint64_t states_sealed, source_bytes, syntax_bytes, world_bytes;
} NLM;
extern NLM nlm;
void nlm_start(void);
#define NLM_KIND(k, expression) __extension__({ const int nlm_was = nlm.kind; nlm.kind = (k); \
    const __auto_type nlm_result = (expression); nlm.kind = nlm_was; nlm_result; })
#endif
''')

def edit(name, pairs, head='#include "nlm.h"\n'):
    p = S / name; s = p.read_text()
    for a, b in pairs:
        assert s.count(a) == 1, (name, s.count(a), a)
        s = s.replace(a, b)
    p.write_text(head + s)

edit('linear_facts.c', [
('    if (search->combinations == MAX_COMBINATIONS)','    if (search->combinations == (nlm.states_limit ? nlm.states_limit : MAX_COMBINATIONS))'),
('''    Search search = {.facts = facts, .maximum = maximum, .atoms = atoms};
    return proves(&search, goal);''', '''    Search search = {.facts = facts, .maximum = maximum, .atoms = atoms};
    const int earlier = nlm_earlier(&search, goal);
    if (earlier < 2)
        return earlier;
    const uint64_t t = nlm_begin();
    const bool found = proves(&search, goal);
    nlm_end(&search, goal, found, t);
    return found;'''),
('''        .facts = facts, .maximum = maximum, .atoms = atoms, .used = used};
    return proves(&search, goal);''', '''        .facts = facts, .maximum = maximum, .atoms = atoms, .used = used};
    const int earlier = nlm_earlier(&search, goal);
    if (earlier < 2)
        return earlier;
    const uint64_t t = nlm_begin();
    const bool found = proves(&search, goal);
    nlm_end(&search, goal, found, t);
    return found;'''),
('''    Search search = {.facts = facts, .maximum = maximum, .atoms = atoms};
    return contradicts(&search);''', '''    Search search = {.facts = facts, .maximum = maximum, .atoms = atoms};
    const int earlier = nlm_earlier(&search, NULL);
    if (earlier < 2)
        return earlier;
    const uint64_t t = nlm_begin();
    const bool found = contradicts(&search);
    nlm_end(&search, NULL, found, t);
    return found;'''),
('''/* Short proofs first''', r'''#include <stdio.h>
#include <stdlib.h>
#include <string.h>
NLM nlm;
static uint64_t *nlm_seen; /* the last bit is the answer */
static size_t nlm_count, nlm_room;
static uint64_t nlm_mix(uint64_t h, uint64_t v)
{
    h = (h ^ v) * UINT64_C(0x9E3779B97F4A7C15);
    return h ^ (h >> 29);
}
static uint64_t nlm_form(uint64_t h, const NLLinearForm *f, const Search *s)
{
    h = nlm_mix(nlm_mix(nlm_mix(h, f->count), (uint64_t)f->constant), (uint64_t)(f->constant >> 64));
    for (size_t i = 0; i < f->count; ++i) {
        const NLWide top = s->maximum(s->atoms, f->terms[i].atom);
        h = nlm_mix(nlm_mix(nlm_mix(h, f->terms[i].atom), (uint64_t)f->terms[i].factor), (uint64_t)top);
    }
    return h;
}
static uint64_t *nlm_slot(uint64_t h)
{
    if (nlm_count * 2 >= nlm_room) {
        uint64_t *const old = nlm_seen;
        const size_t was = nlm_room;
        nlm_room = was ? was * 2 : 1 << 16;
        nlm_seen = calloc(nlm_room, sizeof(*nlm_seen));
        for (size_t i = 0; i < was; ++i)
            if (old[i]) {
                size_t k = (old[i] >> 1) & (nlm_room - 1);
                while (nlm_seen[k])
                    k = (k + 1) & (nlm_room - 1);
                nlm_seen[k] = old[i];
            }
        free(old);
    }
    size_t k = (h >> 1) & (nlm_room - 1);
    while (nlm_seen[k] && nlm_seen[k] >> 1 != h >> 1)
        k = (k + 1) & (nlm_room - 1);
    return &nlm_seen[k];
}
static uint64_t nlm_input(const Search *s, const NLLinearForm *goal)
{
    uint64_t h = goal ? nlm_form(s->used ? 3 : 1, goal, s) : 2;
    for (const NLLinearFact *f = s->facts; f; f = f->next)
        h = nlm_mix(nlm_form(h, &f->form, s), f->unequal);
    return h | 2;
}
/* 0 and 1 are answers of an earlier search, 2 is none. */
static int nlm_earlier(const Search *s, const NLLinearForm *goal)
{
    if (nlm.on < 3)
        return 2;
    const uint64_t t = __rdtsc(), known = *nlm_slot(nlm_input(s, goal));
    nlm.memo_ticks += __rdtsc() - t;
    nlm.memo_hits += known != 0;
    return known ? (int)(known & 1) : 2;
}
static uint64_t nlm_begin(void) { return nlm.on ? __rdtsc() : 0; }
static void nlm_end(const Search *s, const NLLinearForm *goal, bool found, uint64_t t)
{
    if (!nlm.on)
        return;
    const int l = nlm.loop > 0, k = nlm.kind;
    nlm.ticks[l][k] += __rdtsc() - t;
    ++nlm.searches[l][k];
    nlm.states[l][k] += s->combinations;
    nlm.failed[l][k] += !found;
    nlm.failed_states[l][k] += found ? 0 : s->combinations;
    nlm.limit[l][k] += s->combinations == MAX_COMBINATIONS;
    if (found && s->combinations > nlm.most_found[l][k])
        nlm.most_found[l][k] = s->combinations;
    nlm.found_over[l][k] += found && s->combinations > 1000;
    if (s->combinations > nlm.largest_states)
        nlm.largest_states = s->combinations;
    size_t n = 0;
    for (const NLLinearFact *f = s->facts; f; f = f->next)
        ++n;
    nlm.facts[l][k] += n;
    if (n > nlm.largest_facts)
        nlm.largest_facts = n;
    if (nlm.on > 1) {
        const uint64_t h = nlm_input(s, goal);
        uint64_t *const slot = nlm_slot(h);
        if (*slot) {
            ++nlm.again[l][k];
            nlm.again_states[l][k] += s->combinations;
            nlm.differ += (*slot & 1) != found;
        } else {
            *slot = (h & ~UINT64_C(1)) | found;
            ++nlm_count;
        }
    }
}
static void nlm_table(FILE *o, const char *name, uint64_t t[2][NLM_KINDS])
{
    fprintf(o, "\"%s\":[", name);
    for (int l = 0; l < 2; ++l)
        for (int k = 0; k < NLM_KINDS; ++k)
            fprintf(o, "%s%llu", l + k ? "," : "", (unsigned long long)t[l][k]);
    fprintf(o, "],");
}
static void nlm_print(void)
{
    const uint64_t total = __rdtsc() - nlm.t0;
    FILE *const o = fopen(getenv("NLM_OUT"), "a");
    if (!o)
        return;
    fprintf(o, "{");
#define T(x) nlm_table(o, #x, nlm.x)
    T(searches); T(states); T(ticks); T(failed); T(failed_states); T(limit); T(again); T(again_states); T(facts); T(most_found); T(found_over);
#define N(x) fprintf(o, "\"%s\":%llu,", #x, (unsigned long long)nlm.x)
    N(largest_facts); N(largest_states); N(memo_ticks); N(memo_hits); N(differ); N(inquiries); N(inquiry_ticks); N(joins); N(join_pairs); N(cells); N(definitions);
    N(find); N(questions); N(entry_trials); N(prove); N(refused); N(most_trials);
    N(passes); N(bodies); N(definition_bodies); N(nodes); N(clones); N(clone_bytes); N(clone_ticks);
    N(seals); N(seal_bytes); N(compares); N(compare_bytes); N(node_bytes); N(seal_ticks);
    N(states_sealed); N(source_bytes); N(syntax_bytes); N(world_bytes);
    fprintf(o, "\"total\":%llu}\n", (unsigned long long)total);
    fclose(o);
}
void nlm_start(void)
{
    const char *const on = getenv("NLM");
    nlm.on = on && getenv("NLM_OUT") ? atoi(on) : 0;
    nlm.kind = NLM_ASK;
    nlm.states_limit = getenv("NLM_LIMIT") ? strtoull(getenv("NLM_LIMIT"), NULL, 10) : 0;
    nlm.t0 = __rdtsc();
    if (nlm.on)
        atexit(nlm_print);
}

/* Short proofs first''')])

edit('integer_guard.c', [
('''    LinearCell *const cell = malloc(sizeof(*cell));
    if (!cell) {
        l->failed = true;''', '''    ++nlm.cells;
    LinearCell *const cell = malloc(sizeof(*cell));
    if (!cell) {
        l->failed = true;'''),
('''    const NLLinearFact *both = NULL;
    for (size_t i = 0; i < 2; ++i)
        for (const NLLinearFact *f = edges[i]; f; f = f->next)
            if (linear_entails(l, edges[1 - i], f) ||
                (l->beside && linear_entails(l, known[1 - i], f)))''', '''    const NLLinearFact *both = NULL;
    const int nlm_was = nlm.kind;
    nlm.kind = NLM_JOIN;
    ++nlm.joins;
    if (nlm.on) {
        size_t n[2] = {0};
        for (size_t i = 0; i < 2; ++i)
            for (const NLLinearFact *f = known[i]; f; f = f->next)
                ++n[i];
        nlm.join_pairs += n[0] * n[1];
    }
    for (size_t i = 0; i < 2; ++i)
        for (const NLLinearFact *f = edges[i]; f; f = f->next)
            if (linear_entails(l, edges[1 - i], f) ||
                (l->beside && linear_entails(l, known[1 - i], f)))'''),
('''        proves[i] = linear_proves(l, known[i], &l->goal);
''', '''        proves[i] = linear_proves(l, known[i], &l->goal);
    nlm.kind = nlm_was;
'''),
('''                linear_proves(l, facts, &form) && nl_linear_add(&form, &one, 1))''',
 '''                NLM_KIND(NLM_STRICT, linear_proves(l, facts, &form)) && nl_linear_add(&form, &one, 1))'''),
('''    return nl_linear_contradicts(facts, linear_maximum, l->atoms);''',
 '''    return NLM_KIND(NLM_CONTRA, nl_linear_contradicts(facts, linear_maximum, l->atoms));'''),
('''            !nl_linear_agreed(facts, &goal, linear_maximum, l->atoms);''',
 '''            !NLM_KIND(NLM_CONTRA, nl_linear_agreed(facts, &goal, linear_maximum, l->atoms));'''),
('''    const LinearAtom atom = l->atoms[index];
    const NLCheckedNodeView *const n =
        nl_checked_node_view(atom.owner, atom.producer);
    const NLLinearForm self = {.count = 1, .terms = {{index, 1}}};
''', '''    const LinearAtom atom = l->atoms[index];
    const NLCheckedNodeView *const n =
        nl_checked_node_view(atom.owner, atom.producer);
    const NLLinearForm self = {.count = 1, .terms = {{index, 1}}};
    ++nlm.definitions;
'''),
('''        *found = linear_inquiry(&l, goal, path, &contradictory);
''', '''        ++nlm.inquiries;
        const uint64_t nlm_t = nlm.on && !nlm.inquiry_depth++ ? __rdtsc() : 0;
        *found = linear_inquiry(&l, goal, path, &contradictory);
        if (nlm.on && !--nlm.inquiry_depth)
            nlm.inquiry_ticks += __rdtsc() - nlm_t;
'''),
('''            !find_relation(&l, goal, path, found))
            l.failed = true;''', '''            !(++nlm.find, ++nlm.loop, nlm_found = find_relation(&l, goal, path, found), --nlm.loop, nlm_found))
            l.failed = true;'''),
('''    const LinearScope site = {.edge = goal->fragment};
''', '''    const LinearScope site = {.edge = goal->fragment};
    bool nlm_found;
'''),
('''            const bool finds = q >= count;
''', '''            const bool finds = q >= count;
            ++nlm.questions;
'''),
('''    if (!entry_keeps(body, relation, loop_entry(loop, true), kept))
        return false;
    if (!*kept) {''', '''    ++nlm.entry_trials;
    if (!entry_keeps(body, relation, loop_entry(loop, true), kept))
        return false;
    if (loop->trial_count + 1 > nlm.most_trials)
        nlm.most_trials = loop->trial_count + 1;
    if (!*kept) {'''),
('''    const size_t helpers = loop->count;
    const bool closed = loop->closed;
''', '''    const size_t helpers = loop->count;
    const bool closed = loop->closed;
    ++nlm.prove;
'''),
('''        bool kept;
        if (!prove_relation(body, i, &kept))
            return NL_CHECK_OUT_OF_MEMORY;
        if (!kept) {
''', '''        bool kept;
        ++nlm.loop;
        const bool nlm_ok = prove_relation(body, i, &kept);
        --nlm.loop;
        if (!nlm_ok)
            return NL_CHECK_OUT_OF_MEMORY;
        if (!kept) {
            ++nlm.refused;
'''),
('''    size_t first;
    if (!relations_kept(body, replay_path(&path), &first))
        return NL_CHECK_OUT_OF_MEMORY;''', '''    size_t first;
    ++nlm.loop;
    const bool nlm_ok = relations_kept(body, replay_path(&path), &first);
    --nlm.loop;
    if (!nlm_ok)
        return NL_CHECK_OUT_OF_MEMORY;''')])

s = (S / 'semantic_check.c').read_text()
edit('semantic_check.c', [
('check_body:\n', 'check_body:\n    ++nlm.passes;\n'),
('    ++*caller->body_budget;\n    NLSemanticContext *c = caller->context;\n', '    ++*caller->body_budget;\n    ++nlm.bodies;\n    NLSemanticContext *c = caller->context;\n'),
('''                                  bool owner_selector, size_t arm)
{
    NLFunctionEntry *entry''', '''                                  bool owner_selector, size_t arm)
{
    ++nlm.definition_bodies;
    NLFunctionEntry *entry'''),
('    (void)host(check, nl_checked_add(check->artifact, node, &id), node.span);\n    return id;\n', '    ++nlm.nodes;\n    (void)host(check, nl_checked_add(check->artifact, node, &id), node.span);\n    return id;\n')])

# the clone: every byte that is asked for
p = S / 'semantic.c'; s = p.read_text()
a = s.index('NLCheckStatus nl_sem_clone(const NLSemanticContext *source,')
b = s.index('\n}\n', a) + 3
body = s[a:b].replace('nl_sem_clone(', 'nlm_clone(', 1)
s = s[:a] + 'static ' + body + '''
NLCheckStatus nl_sem_clone(const NLSemanticContext *source,
                           NLSemanticContext **out)
{
    ++nlm.clones;
    if (!nlm.on)
        return nlm_clone(source, out);
    nlm.clone_bytes += sizeof(*source) + source->type_count * sizeof(*source->types) +
        source->binding_count * sizeof(*source->bindings) + source->value_count * sizeof(*source->values) +
        source->place_count * sizeof(*source->places) + source->domain_count * sizeof(*source->domains) +
        source->scope_count * sizeof(*source->scopes) + source->function_count * sizeof(*source->functions) +
        source->region_count * sizeof(*source->regions) + source->occurrence_count * sizeof(*source->occurrences);
    const uint64_t t = nlm.clone_depth++ ? 0 : __rdtsc();
    const NLCheckStatus status = nlm_clone(source, out);
    if (!--nlm.clone_depth)
        nlm.clone_ticks += __rdtsc() - t;
    return status;
}
''' + s[b:]
p.write_text('#include "nlm.h"\n' + s)

edit('h_result_state_internal.h', [('    s->used += size;\n    return true;\n', '''    s->used += size;
    if (s->bytes)
        *(s->compare ? &nlm.compare_bytes : &nlm.seal_bytes) += size;
    return true;
'''),
('    return n == NULL;\n', '''    if (s->bytes && !s->compare)
        nlm.syntax_bytes += sizeof(*tree) + tree->node_count * sizeof(*tree->nodes);
    return n == NULL;
'''),
('    return result_source(s, f->source) && result_world(s, c) &&', '''    const size_t nlm_a = s->used;
    if (!result_source(s, f->source))
        return false;
    const size_t nlm_b = s->used;
    if (!result_world(s, c))
        return false;
    if (s->bytes && !s->compare) {
        ++nlm.states_sealed;
        nlm.source_bytes += nlm_b - nlm_a;
        nlm.world_bytes += s->used - nlm_b;
    }
    return''')])
p = S / 'h_origin_internal.c'; s = p.read_text()
for name, sig, call in (('nl_h_custody_seal_result', None, None), ('nl_h_custody_result_valid', None, None)):
    m = re.search(r'\n(NLCheckStatus|bool) ' + name + r'\(([^)]*)\)\n\{', s); e = s.index('\n}\n', m.end()) + 3
    params = m[2]; names = ', '.join(re.findall(r'(\w+)\s*(?:,|$)', params))
    text = s[m.start():e].replace(f'{m[1]} {name}(', f'static {m[1]} nlm_{name}(', 1)
    count = 'seals' if 'seal' in name else 'compares'
    s = s[:m.start()] + text + f'''{m[1]} {name}({params})
{{
    ++nlm.{count};
    const uint64_t t = nlm.on && !nlm.seal_depth++ ? __rdtsc() : 0;
    const {m[1]} result = nlm_{name}({names});
    if (nlm.on && !--nlm.seal_depth)
        nlm.seal_ticks += __rdtsc() - t;
    return result;
}}
''' + s[e:]
s = s.replace('''             !memcmp(f->nodes, p->issued_nodes,''', '''             (nlm.node_bytes += p->issued_node_count * sizeof(*p->issued_nodes), 1) &&
             !memcmp(f->nodes, p->issued_nodes,''')
p.write_text('#include "nlm.h"\n' + s)
p = S / 'main.c'; s = p.read_text()
s, n = re.subn(r'\nint main\(([^)]*)\)\n\{\n', lambda m: '\n#include "nlm.h"' + m[0] + '    nlm_start();\n', s); assert n == 1
p.write_text(s)
