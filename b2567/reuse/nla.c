#include <stdio.h>
/* ---- throwaway prototype A (#2567): the checked definition answers a call ---- */
size_t nla_level = SIZE_MAX, nla_hits, nla_retries, nla_used, nla_cap, nla_capped, nla_why[8];
static bool nla_over;
static size_t nla_limit(void) { const char *e = getenv("NLA_CAP"); return e ? (size_t)atoi(e) : 128; }
const NLCheckedFragment *nla_walked[4096];
static bool nla_defined[4096], nla_busy[4096], nla_exits[4096];
static const Check *nla_registration;
static bool check_definition(Check *, size_t);
static int nla_mode(void)
{
    static int m = -1;
    if (m < 0) { const char *e = getenv("NLA"); m = e ? atoi(e) : 3; }
    return m; /* 1: definitions, 2: entry walks */
}
static bool nla_data(const NLSemanticContext *c, NLTypeId t, size_t depth)
{
    const NLTypeEntry *e = &c->types[t - 1];
    if (depth > 16 || e->view.owns_heap || e->foreign || e->linked) return false;
    if (e->view.kind == NL_TYPE_UNIT || e->view.kind == NL_TYPE_BOOL ||
        nl_integer_kind(e->view.kind)) return true;
    if (nl_fixed_array_type(c, t)) return nla_data(c, e->view.target, depth + 1);
    if (nl_ordinary_copy_product_type(c, t)) {
        for (size_t i = 0; i < e->view.field_count; ++i)
            if (!nla_data(c, e->field_types[i], depth + 1)) return false;
        return true;
    }
    if (nl_ordinary_copy_sum_type(c, t)) {
        for (size_t i = 0; i < e->view.variant_count; ++i)
            if (e->variant_types[i] && !nla_data(c, e->variant_types[i], depth + 1)) return false;
        return true;
    }
    return false;
}
static bool nla_apart(const NLSemanticContext *c, NLValueId a, NLValueId b)
{
    const NLSemanticValueView x = c->values[a - 1], y = c->values[b - 1];
    const bool sx = c->types[x.type - 1].view.kind == NL_TYPE_SPAN,
               sy = c->types[y.type - 1].view.kind == NL_TYPE_SPAN;
    /* The definition lets all spans of one element type overlap. */
    if (sx && sy && c->types[x.type - 1].view.target == c->types[y.type - 1].view.target) return true;
    for (size_t i = 0; i < nl_sem_ref_count(x); ++i)
        for (size_t j = 0; j < nl_sem_ref_count(y); ++j)
            if (nl_fixed_overlap(c, nl_sem_ref_fact(x, i).place, nl_sem_ref_fact(y, j).place)) return false;
    return true;
}
/* Break one condition on purpose: overlap, assumed, loan, write. */
static bool nla_fault(const char *n) { const char *e = getenv("NLA_FAULT"); return e && !strcmp(e, n); }
static bool foreign_effect(Check *, NLValueId, NLTypeId, NLSourceSpan);
/* 1: answered, 0: walk the body, -1: failed */
static int nla_answer(Check *caller, NLCheckedNodeId call_id, const NLFunctionEntry *f, const NLCheckedNodeId *arguments)
{
    NLSemanticContext *c = caller->context;
    const size_t id = view(caller, call_id)->function;
    size_t depth = 0;
    for (const Check *k = caller; k; k = k->caller) ++depth;
    if (nla_level != SIZE_MAX && caller->definition && !nla_defined[id] && !nla_busy[id] && nla_registration &&
        f->kind == NL_CHECKED_REGISTERED_CALL && !f->body->foreign) {
        const size_t level = nla_level, used = nla_used, cap = nla_cap;
        const bool over = nla_over;
        Check trial = *nla_registration;
        (void)check_definition(&trial, id); /* callee first, whatever its name */
        nla_level = level; nla_used = used; nla_cap = cap; nla_over = over;
    }
    if (nla_level == SIZE_MAX || depth <= nla_level || !nla_defined[id] || caller->paths ||
        !(nla_mode() & (caller->definition ? 1 : 2)) ||
        (!caller->definition && (!nla_walked[id] || caller->artifact == caller->origin_root)) ||
        f->kind != NL_CHECKED_REGISTERED_CALL || f->body->foreign || f->caller_effects ||
        f->hidden_dependencies || f->owner_receiver || f->owner_producer || f->custody_recipient)
        return 0;
    if (!nla_data(c, f->result, 0)) return ++nla_why[0], 0;
    NLValueId v[NL_SEMANTIC_MAX_PARAMETERS] = {0};
    for (size_t i = 0; i < f->count; ++i) {
        const NLSemanticTypeView t = c->types[f->parameters[i] - 1].view;
        const NLCheckedNodeView *a = view(caller, arguments[i]);
        if (a->result_count == 1) v[i] = a->results[0].value;
        if (nla_data(c, f->parameters[i], 0)) { v[i] = 0; continue; }
        if ((t.kind != NL_TYPE_REF && t.kind != NL_TYPE_SPAN) || t.is_exclusive || !v[i] ||
            !nla_data(c, t.target, 0)) return ++nla_why[1], 0;
        const NLSemanticValueView r = c->values[v[i] - 1];
        if (t.kind == NL_TYPE_SPAN && !r.span_length) return ++nla_why[2], 0;
        if (r.reference_count && !one_of_elements(c, v[i])) return ++nla_why[2], 0;
        for (size_t k = 0; k < nl_sem_ref_count(r); ++k) {
            const NLReferenceFacts q = nl_sem_ref_fact(r, k);
            if (!q.place || !q.scope || q.occurrence_dependency || (q.assumed && !nla_fault("assumed")) ||
                !unplaced_independent_root(c->places[outermost_place(c, q.place) - 1]) ||
                (nl_ordinary_copy_sum_type(c, t.target) && c->places[q.place - 1].parent_aggregate)) return ++nla_why[3], 0;
        }
        for (size_t j = 0; j < i; ++j)
            if (v[j] && !nla_fault("overlap") && (t.access == NL_ACCESS_WRITE ||
                 c->types[f->parameters[j] - 1].view.access == NL_ACCESS_WRITE) &&
                !nla_apart(c, v[i], v[j])) return ++nla_why[4], 0;
    }
    const NLSourceSpan span = view(caller, call_id)->span;
    for (size_t i = 0; i < f->count; ++i) {
        if (!v[i]) continue;
        if (!reference_live(caller, v[i], span)) { if (getenv("NLA_DBG")) fprintf(stderr, "dead %s\n", caller->diagnostic.diagnostic.code); return -1; }
        const NLSemanticValueView r = c->values[v[i] - 1];
        for (size_t k = 0; !nla_fault("loan") && k < nl_sem_ref_count(r); ++k)
            if (conflicts(caller, nl_sem_ref_fact(r, k).place, PLACE_ACCESS, v[i], span)) return -1;
        nla_noallow = nla_fault("loan");
        const bool effect = nla_fault("write") || foreign_effect(caller, v[i], f->parameters[i], span);
        nla_noallow = false;
        if (!effect) { if (getenv("NLA_DBG")) fprintf(stderr, "effect refused %s\n", caller->diagnostic.diagnostic.code); return -1; }
    }
    NLCheckedNodeView *n = view(caller, call_id);
    n->type = f->result;
    n->result_count = 0;
    n->summarised = true;
    if (f->result != nl_semantic_unit_type(c)) {
        const NLValueId r = unknown_product_member(caller, f->result, span, 0);
        if (!r) return -1;
        n = view(caller, call_id);
        n->result_count = 1;
        n->results[0] = (NLCheckedResult){f->result, r};
    }
    ++nla_hits;
    return 1;
}

static bool run_body(Check *caller, NLCheckedNodeId call_id,
                     const NLFunctionEntry *function,
                     const NLCheckedNodeId *arguments,
                     NLTypeId expected_parameter)
{
    const int nla = nla_answer(caller, call_id, function, arguments);
    if (nla) return nla > 0;
    if (nla_cap && ++nla_used > nla_cap) {
        nla_over = true;
        fail(caller, NL_CHECK_RESOURCE_LIMIT, view(caller, call_id)->span, "NLA-CAP", "");
        return false;
    }
