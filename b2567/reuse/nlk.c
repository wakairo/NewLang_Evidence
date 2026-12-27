/* ---- throwaway measurement B (#2567): shadow of a keyed answer ---- */
#include <stdarg.h>
#include <stdio.h>
/* what a key leaves out: one part per bit */
enum { K_FACTS = 1, K_PATH = 2, K_CONTENT = 4, K_BORROW = 8, K_OWNER = 16, K_ASSUMED = 32, K_ALIAS = 64, K_BITS = 7 };
typedef struct { char *s; size_t n, cap; } KStr;
static void kput(KStr *k, const char *f, ...)
{
    if (k->cap - k->n < 512) { k->cap = k->cap * 2 + 1024; k->s = realloc(k->s, k->cap); }
    va_list a; va_start(a, f); k->n += (size_t)vsnprintf(k->s + k->n, k->cap - k->n, f, a); va_end(a);
}
typedef struct { const NLSemanticContext *c; unsigned drop; KStr *k; NLValueId v[512]; size_t vn; NLPlaceId p[512]; size_t pn; } KWalk;
static void kval(KWalk *w, NLValueId id, int depth);
static void kplace(KWalk *w, NLPlaceId id, int depth)
{
    if (!id) { kput(w->k, "p0 "); return; }
    for (size_t i = 0; i < w->pn; ++i) if (w->p[i] == id) { kput(w->k, w->drop & K_ALIAS ? "p " : "p%zu ", i + 1); if (!(w->drop & K_ALIAS)) return; else break; }
    if (w->pn < 512) w->p[w->pn++] = id;
    const NLSemanticPlaceView q = w->c->places[id - 1];
    kput(w->k, "P(t%zu %d%d%d ", q.type, q.live, q.independent_root, q.implicit_local);
    if (!(w->drop & K_OWNER)) kput(w->k, "d%d r%d ", q.governing_domain ? 1 : 0, q.placement.region ? 1 : 0);
    if (q.parent_aggregate) { kput(w->k, "in%zu ", q.parent_field_index); if (depth < 12) kplace(w, q.parent_aggregate, depth + 1); }
    if (q.parent_sum && depth < 12) { kput(w->k, "insum "); kplace(w, q.parent_sum, depth + 1); }
    if (w->drop & K_CONTENT) kput(w->k, "?"); else if (depth < 12) kval(w, q.current_value, depth + 1);
    kput(w->k, ")");
}
static void kval(KWalk *w, NLValueId id, int depth)
{
    if (!id) { kput(w->k, "v0 "); return; }
    for (size_t i = 0; i < w->vn; ++i) if (w->v[i] == id) { if (!(w->drop & K_ALIAS)) { kput(w->k, "v%zu ", i + 1); return; } break; }
    if (w->vn < 512) w->v[w->vn++] = id;
    const NLSemanticValueView v = w->c->values[id - 1];
    kput(w->k, "V(t%zu ", v.type);
    if (!(w->drop & K_OWNER)) kput(w->k, "c%d a%d ", v.carrier == NL_CARRIER_ENDED, v.allocation_region ? 1 : 0);
    if (!(w->drop & K_FACTS)) {
        if (v.scalar_known) kput(w->k, "=%zu ", v.scalar_value);
        if (v.scalar_bounds.present) kput(w->k, "[%llu,%llu]%d%d%d ", (unsigned long long)v.scalar_bounds.lower, (unsigned long long)v.scalar_bounds.upper, v.scalar_bounds.excludes_zero, v.scalar_bounds.excludes_ones, v.scalar_bounds.unentered);
        kput(w->k, "s%zu,%zu,%d,%d ", v.span_start, v.span_length, v.span_open, v.span_formal);
        kput(w->k, "x%zu/%u ", v.variant, v.absent_variants);
    }
    for (size_t i = 0; depth < 14 && i < nl_sem_ref_count(v); ++i) {
        const NLReferenceFacts r = nl_sem_ref_fact(v, i);
        if (!r.place && !r.scope) continue;
        kput(w->k, "R(%d%d%d ", r.provenance, r.readable, r.writable);
        if (!(w->drop & K_BORROW)) kput(w->k, "s%d o%d ", r.scope ? (w->c->scopes[r.scope - 1].active ? 2 : 1) : 0, r.occurrence_dependency ? 1 : 0);
        if (!(w->drop & K_ASSUMED)) kput(w->k, "u%d ", r.assumed);
        kplace(w, r.place, depth + 1); kput(w->k, ")");
    }
    if (depth < 14) {
        if (v.length_value) kval(w, v.length_value, depth + 1);
        if (v.sum_payload && !(w->drop & K_FACTS)) kval(w, v.sum_payload, depth + 1);
        for (size_t i = 0; i < v.field_count && i < 64; ++i) kval(w, v.fields[i], depth + 1);
        for (size_t i = 0; !(w->drop & K_FACTS) && i < NL_SEMANTIC_MAX_VARIANTS; ++i) if (v.payload_bounds[i]) kval(w, v.payload_bounds[i], depth + 1);
    }
    kput(w->k, ")");
}
typedef struct KEnt { struct KEnt *next; unsigned bit; char *key, *ans; } KEnt;
static KEnt *ktab[4096];
size_t nlk_calls, nlk_hit[8], nlk_bad[8], nlk_need, nlk_saved_depth;
static bool nlk_seen;
static void nlk_reset(void) { for (size_t i = 0; i < 4096; ++i) { while (ktab[i]) { KEnt *e = ktab[i]; ktab[i] = e->next; free(e->key); free(e->ans); free(e); } } }
static bool nlk_on(void) { static int m = -1; if (m < 0) m = getenv("NLK") != NULL; return m; }
static bool walk_body(Check *, NLCheckedNodeId, const NLFunctionEntry *, const NLCheckedNodeId *, NLTypeId);
static bool run_body(Check *caller, NLCheckedNodeId call_id, const NLFunctionEntry *f, const NLCheckedNodeId *arguments, NLTypeId expected)
{
    if (!nlk_on() || caller->paths || f->owner_receiver || f->owner_producer || f->custody_recipient) return walk_body(caller, call_id, f, arguments, expected);
    NLSemanticContext *c = caller->context;
    const NLFunctionEntry fn = *f;
    NLTypeId params[NL_SEMANTIC_MAX_PARAMETERS]; memcpy(params, fn.parameters, fn.count * sizeof *params);
    char *keys[K_BITS + 1];
    static KWalk w; NLPlaceId reach[512]; size_t reached = 0;
    for (int b = K_BITS; b >= 0; --b) {
        KStr k = {0};
        w = (KWalk){.c = c, .drop = b ? 1u << (b - 1) : 0, .k = &k};
        const unsigned d = w.drop;
        kput(&k, "f%zu def%d ", view(caller, call_id)->function, caller->definition);
        if (!(d & K_PATH)) kput(&k, "it%d un%d paths%d cl%d loop%d ", caller->iterating, caller->unreached, caller->paths != NULL, caller->closing_call, caller->loop != NULL);
        for (size_t i = 0; i < fn.count; ++i) {
            const NLCheckedNodeView a = *view(caller, arguments[i]);
            kput(&k, "| t%zu use%d w%d n%zu ", a.type, a.value_use, a.contextually_weakened, a.result_count);
            if (a.result_count != 1) continue;
            const NLIntegerType *t = nl_integer_kind(c->types[a.type - 1].view.kind);
            NLIntegerRange r = t ? nl_integer_type_range(t) : (NLIntegerRange){0};
            if (t && !(d & K_PATH) && nl_integer_expression_range(caller->artifact, c, arguments[i], t, checked_expression_range, caller, &r)) {
                const unsigned char *p = (const unsigned char *)&r; kput(&k, "r");
                for (size_t q = 0; q < sizeof r; ++q) kput(&k, "%02x", p[q]);
            }
            kval(&w, a.results[0].value, 0);
        }
        if (!(d & K_BORROW)) {
            const size_t n = w.pn;
            for (size_t v = 0; v < c->value_count; ++v) {
                const NLSemanticValueView x = c->values[v];
                const NLSemanticTypeView t = c->types[x.type - 1].view;
                if (x.carrier == NL_CARRIER_ENDED || (t.kind != NL_TYPE_REF && t.kind != NL_TYPE_SPAN)) continue;
                for (size_t j = 0; j < nl_sem_ref_count(x); ++j) {
                    const NLReferenceFacts q = nl_sem_ref_fact(x, j);
                    if (!q.place || (q.scope && !c->scopes[q.scope - 1].active)) continue;
                    for (size_t i = 0; i < n; ++i) if (nl_fixed_overlap(c, w.p[i], q.place)) { kput(&k, "live(t%zu p%zu) ", x.type, i); break; }
                }
            }
        }
        keys[b] = k.s;
        if (!b) { reached = w.pn; memcpy(reach, w.p, sizeof reach); }
    }
    ++nlk_calls;
    const bool outer = nlk_seen;
    unsigned h0 = 5381; for (const char *s = keys[0]; *s; ++s) h0 = h0 * 33 + (unsigned char)*s;
    KEnt *known = ktab[h0 % 4096]; while (known && (known->bit || strcmp(known->key, keys[0]))) known = known->next;
    if (!outer && !known) ++nlk_need;
    if (known) nlk_seen = true;
    const bool ok = walk_body(caller, call_id, &fn, arguments, expected);
    nlk_seen = outer;
    KStr a = {0};
    if (ok) {
        static KWalk r; r = (KWalk){.c = c, .k = &a};
        const NLCheckedNodeView *n = view(caller, call_id);
        kput(&a, "n%zu T%d ", n->result_count, n->terminates);
        if (n->result_count == 1) { kval(&r, n->results[0].value, 0);
            const NLIntegerType *t = n->type ? nl_integer_kind(c->types[n->type - 1].view.kind) : NULL; NLIntegerRange g = t ? nl_integer_type_range(t) : (NLIntegerRange){0};
            if (t && nl_integer_expression_range(caller->artifact, c, call_id, t, checked_expression_range, caller, &g)) { const unsigned char *p = (const unsigned char *)&g; for (size_t q = 0; q < sizeof g; ++q) kput(&a, "%02x", p[q]); } }
        for (size_t i = 0; i < reached; ++i) { kput(&a, "\n@"); r.pn = r.vn = 0; kplace(&r, reach[i], 0); }
    } else kput(&a, "FAIL %s", caller->diagnostic.diagnostic.code);
    for (int b = 0; b <= K_BITS; ++b) {
        unsigned h = 5381; for (const char *s = keys[b]; *s; ++s) h = h * 33 + (unsigned char)*s;
        KEnt *e = ktab[h % 4096]; while (e && (e->bit != (unsigned)b || strcmp(e->key, keys[b]))) e = e->next;
        if (e) {
            ++nlk_hit[b];
            if (strcmp(e->ans, a.s)) { ++nlk_bad[b]; if (getenv("NLK_SHOW") && atoi(getenv("NLK_SHOW")) == b) fprintf(stderr, "KEY %s\nOLD %s\nNEW %s\n", keys[b], e->ans, a.s); }
            free(keys[b]);
        } else if (ok) { e = malloc(sizeof *e); *e = (KEnt){ktab[h % 4096], (unsigned)b, keys[b], strdup(a.s)}; ktab[h % 4096] = e; }
        else free(keys[b]);
    }
    free(a.s);
    return ok;
}

