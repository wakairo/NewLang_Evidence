p='/tmp/m/sum/src/semantic_check.c'; s=open(p).read()
A='''static NLCheckedNodeId call_resolved(Check *check, const NLSyntaxView *syntax,
                                     NLTypeId expected_parameter,
                                     size_t function_id)
{'''
assert s.count(A)==1
new=r'''
/* ---- EXPERIMENT #2567: a call that uses a summary, not the body ---- */
typedef struct SumShape {
    bool known;
    NLScalarBounds bounds;
    size_t variant;
    uint32_t absent;
    size_t count;
    struct SumShape *parts; /* fields, or one per variant */
} SumShape;
typedef struct SumFrame { bool changed; size_t count; struct SumFrame *parts; } SumFrame;
typedef struct { char *name; bool noexit; SumShape result; struct SumFormula *formula; SumFrame frame[NL_SEMANTIC_MAX_PARAMETERS]; } SumEntry;
static SumEntry *sum_entries; static size_t sum_count;
static NLValueId unknown_product_member(Check *, NLTypeId, NLSourceSpan, size_t);
static bool foreign_effect(Check *, NLValueId, NLTypeId, NLSourceSpan);
static bool forget_place(Check *, NLPlaceId, NLSourceSpan);
static NLValueId receive_aggregate_members(Check *, NLSemanticValueView, NLSourceSpan);
static NLValueId *draft_ids(Check *, size_t, NLSourceSpan);
static const NLIntegerType *checked_integer(const NLSemanticContext *, NLTypeId);
static NLTypeId foreign_carrier(const NLSemanticContext *, NLTypeId);
static bool element_change_allowed(Check *, NLPlaceId, NLValueId, NLSourceSpan);
static void refresh_sum_bindings(Check *, NLPlaceId);

/* level: 0 all by summary R0W0, digits "RW"; 'F' the body */
static const char *sum_level(const char *name)
{
    static char out[3];
    const char *all = getenv("NL_SUM"), *one = getenv("NL_ONE");
    if (!all) return NULL;
    const size_t n = strlen(name);
    for (const char *at = one; at && *at;) {
        const char *end = strchr(at, ',');
        const size_t len = end ? (size_t)(end - at) : strlen(at);
        if (len == n + 3 && !strncmp(at, name, n) && at[n] == '=') {
            memcpy(out, at + n + 1, 2); out[2] = 0;
            return out[0] == 'F' ? NULL : out;
        }
        at = end ? end + 1 : at + len;
    }
    return all[0] == 'F' ? NULL : all;
}
static bool sum_plain(const NLSemanticContext *c, NLTypeId type, size_t depth)
{
    if (!type) return true;
    if (depth > 12) return false;
    const NLTypeEntry *t = &c->types[type - 1];
    if (checked_integer(c, type) || t->view.kind == NL_TYPE_BOOL || t->view.kind == NL_TYPE_UNIT || t->view.kind == NL_TYPE_U8)
        return true;
    if (!t->view.is_copy || t->foreign) return false;
    if (t->view.kind == NL_TYPE_SUM) {
        for (size_t i = 0; i < t->view.variant_count; ++i)
            if (!sum_plain(c, t->variant_types[i], depth + 1)) return false;
        return true;
    }
    if (!nl_ordinary_copy_product_type(c, type) && !nl_fixed_array_type(c, type)) return false;
    if (t->view.kind == NL_TYPE_ARRAY) return sum_plain(c, t->view.target, depth + 1);
    for (size_t i = 0; i < t->view.field_count; ++i)
        if (!sum_plain(c, t->field_types[i], depth + 1)) return false;
    return true;
}
/* why the form is outside, or NULL */
static const char *sum_form(const NLSemanticContext *c, const NLFunctionEntry *f)
{
    if (f->owner_receiver) return "owner-receiver";
    if (!sum_plain(c, f->result, 0)) {
        const NLSemanticTypeView r = c->types[f->result - 1].view;
        const NLTypeId o = c->types[f->result - 1].option_target;
        if (r.kind == NL_TYPE_REF || r.kind == NL_TYPE_SPAN ||
            (o && (c->types[o - 1].view.kind == NL_TYPE_REF || c->types[o - 1].view.kind == NL_TYPE_SPAN)))
            return "result-borrow";
        return r.is_copy ? "result-other" : "result-owner";
    }
    for (size_t i = 0; i < f->count; ++i) {
        const NLTypeId p = f->parameters[i];
        if (sum_plain(c, p, 0)) continue;
        const NLTypeId q = nl_span_option_type(c, p) ? foreign_carrier(c, p) : p;
        const NLSemanticTypeView t = c->types[q - 1].view;
        if (t.kind == NL_TYPE_REF || t.kind == NL_TYPE_SPAN) {
            if (sum_plain(c, t.target, 0)) continue;
            return t.access == NL_ACCESS_WRITE ? "param-ref-write-owner" : "param-ref-read-owner";
        }
        return t.is_copy ? "param-other" : "param-owner";
    }
    return NULL;
}
static NLSemanticValueView sum_carried(const NLSemanticContext *c, NLValueId id)
{
    NLSemanticValueView v = c->values[id - 1];
    if (nl_span_option_type(c, v.type)) {
        id = nl_span_option_payload(v);
        return id ? c->values[id - 1] : (NLSemanticValueView){0};
    }
    return v;
}
static bool sum_borrow(const NLSemanticContext *c, NLSemanticValueView v)
{
    return v.type && (c->types[v.type - 1].view.kind == NL_TYPE_REF || c->types[v.type - 1].view.kind == NL_TYPE_SPAN);
}
static bool sum_part(const NLSemanticContext *c, NLSemanticValueView v, NLPlaceId root)
{
    return c->types[v.type - 1].view.kind == NL_TYPE_SPAN &&
           !c->types[c->places[root - 1].type - 1].view.unknown_extent &&
           !v.span_open && !v.span_formal;
}
/* 0 apart, 1 may meet */
static bool sum_meet(const NLSemanticContext *c, NLSemanticValueView a, NLSemanticValueView b)
{
    for (size_t i = 0; i < nl_sem_ref_count(a); ++i)
        for (size_t j = 0; j < nl_sem_ref_count(b); ++j) {
            const NLPlaceId p = nl_sem_ref_fact(a, i).place, q = nl_sem_ref_fact(b, j).place;
            if (!p || !q) return true;
            const bool pp = sum_part(c, a, p), qq = sum_part(c, b, q);
            const size_t n = pp ? a.span_length : 1, m = qq ? b.span_length : 1;
            for (size_t x = 0; x < n; ++x)
                for (size_t y = 0; y < m; ++y)
                    if (nl_fixed_overlap(c, pp ? c->places[p - 1].fixed_fields[a.span_start + x] : p,
                                         qq ? c->places[q - 1].fixed_fields[b.span_start + y] : q))
                        return true;
        }
    return false;
}
static void sum_record_shape(const NLSemanticContext *c, NLValueId id, SumShape *o, size_t depth)
{
    if (!id || depth > 12) return;
    const NLSemanticValueView *v = &c->values[id - 1];
    const NLTypeEntry *t = &c->types[v->type - 1];
    o->known = true;
    o->bounds = v->scalar_bounds;
    const NLIntegerType *k = checked_integer(c, v->type);
    if (v->scalar_known && k) {
        const uint64_t x = v->scalar_value ^ nl_integer_sign(k);
        o->bounds = (NLScalarBounds){.present = true, .lower = x, .upper = x};
    }
    o->variant = v->variant; o->absent = v->absent_variants;
    if (t->view.kind == NL_TYPE_SUM) {
        o->count = t->view.variant_count;
        o->parts = calloc(o->count + 1, sizeof(SumShape));
        for (size_t i = 0; i < o->count; ++i)
            sum_record_shape(c, v->variant ? (v->variant == i + 1 ? v->sum_payload : 0) : nl_sem_payload_bounds(v, i + 1), &o->parts[i], depth + 1);
    } else if (v->field_count) {
        o->count = v->field_count;
        o->parts = calloc(o->count, sizeof(SumShape));
        for (size_t i = 0; i < o->count; ++i) sum_record_shape(c, v->fields[i], &o->parts[i], depth + 1);
    }
}
static bool sum_tells(const SumShape *o)
{
    bool tells = o->known && o->bounds.present;
    for (size_t i = 0; !tells && i < o->count; ++i) tells = sum_tells(&o->parts[i]);
    return tells;
}
static NLValueId sum_shaped(Check *check, NLTypeId type, const SumShape *o, NLSourceSpan span)
{
    NLSemanticContext *const c = check->context;
    const NLTypeEntry *t = &c->types[type - 1];
    if (!o || !o->known) return unknown_product_member(check, type, span, 0);
    NLSemanticValueView v = {.type = type};
    if (t->view.kind == NL_TYPE_SUM && nl_ordinary_copy_sum_type(c, type)) {
        NLValueId bounds[NL_SEMANTIC_MAX_VARIANTS] = {0};
        v.variant = o->variant; v.absent_variants = o->variant ? 0 : o->absent;
        for (size_t i = 0; i < t->view.variant_count; ++i) {
            const NLTypeId p = c->types[type - 1].variant_types[i];
            if (!p || (v.variant && v.variant != i + 1) || (!v.variant && !sum_tells(&o->parts[i]))) continue;
            const NLValueId id = sum_shaped(check, p, &o->parts[i], span);
            if (!id) return 0;
            if (v.variant) v.sum_payload = id; else { nl_sem_end_value(c, id); bounds[i] = id; }
        }
        if (!host(check, nl_sem_set_payload_bounds(c, &v, bounds), span)) return 0;
        const NLValueId id = new_value(check, v, span);
        if (id && v.sum_payload) { c->values[v.sum_payload - 1].carrier = NL_CARRIER_SUM; c->values[v.sum_payload - 1].sum_owner = id; }
        return id;
    }
    if (nl_ordinary_copy_product_type(c, type) && o->count == t->view.field_count) {
        NLValueId *const m = draft_ids(check, o->count, span);
        if (!m) return 0;
        v.field_count = o->count; v.fields = m;
        for (size_t i = 0; i < o->count; ++i)
            if (!(m[i] = sum_shaped(check, c->types[type - 1].field_types[i], &o->parts[i], span))) return 0;
        return receive_aggregate_members(check, v, span);
    }
    if (checked_integer(c, type)) { v.scalar_bounds = o->bounds; return new_value(check, v, span); }
    return unknown_product_member(check, type, span, 0);
}
typedef struct SumBefore { NLValueId value; size_t count; struct SumBefore *parts; } SumBefore;
static void sum_before(const NLSemanticContext *c, NLPlaceId p, SumBefore *o)
{
    if (!p) return;
    const NLSemanticPlaceView *v = &c->places[p - 1];
    o->value = v->current_value; o->count = v->fixed_field_count;
    if (o->count) o->parts = calloc(o->count, sizeof(SumBefore));
    for (size_t i = 0; i < o->count; ++i) sum_before(c, v->fixed_fields[i], &o->parts[i]);
}
static int sum_missed; /* an effect that the entry and the exit do not show */
static bool sum_after(const NLSemanticContext *c, NLPlaceId p, const SumBefore *b, SumFrame *o, bool marked, const char *name)
{
    if (!p) return false;
    marked |= sum_marks && p < sum_marks_size && sum_marks[p];
    const NLSemanticPlaceView *v = &c->places[p - 1];
    o->count = v->fixed_field_count;
    if (o->count) {
        o->parts = calloc(o->count, sizeof(SumFrame));
        for (size_t i = 0; i < o->count; ++i)
            o->changed |= sum_after(c, v->fixed_fields[i], i < b->count ? &b->parts[i] : &(SumBefore){0}, &o->parts[i], marked, name);
        return o->changed;
    }
    const bool differs = v->current_value != b->value;
    if (getenv("NL_AUDIT") && differs != marked)
        fprintf(stderr, "AUDIT %s %s\\n", differs ? "UNMARKED" : "RESTORED", name);
    return o->changed = differs || (marked && !getenv("NL_DIFF"));
}
static NLPlaceId sum_root(const NLSemanticContext *c, NLValueId id)
{
    const NLSemanticValueView v = sum_carried(c, id);
    return sum_borrow(c, v) && !v.reference_count ? v.reference.place : 0;
}
static bool sum_forget(Check *check, NLPlaceId p, const SumFrame *f, NLValueId argument, bool act, NLSourceSpan span)
{
    if (!f->changed) return true;
    NLSemanticContext *const c = check->context;
    if (f->count && f->count == c->places[p - 1].fixed_field_count) {
        for (size_t i = 0; i < f->count; ++i)
            if (!sum_forget(check, c->places[p - 1].fixed_fields[i], &f->parts[i], argument, act, span)) return false;
        return true;
    }
    return act ? forget_place(check, p, span) : element_change_allowed(check, p, argument, span);
}
static const SumEntry *sum_find(const char *name)
{
    for (size_t i = sum_count; i--;) if (!strcmp(sum_entries[i].name, name)) return &sum_entries[i];
    return NULL;
}
static void sum_drop(const char *name) { for (size_t i = 0; i < sum_count; ++i) if (!strcmp(sum_entries[i].name, name)) sum_entries[i].name = ""; }
static Check *sum_registration;
static size_t sum_open[4096], sum_depth;
static bool check_definition(Check *, size_t);
static const SumEntry *sum_demand(size_t id, const char *name)
{
    const SumEntry *e = sum_find(name);
    if (e || !sum_registration || sum_depth == 4096) return e;
    for (size_t i = 0; i < sum_depth; ++i) if (sum_open[i] == id) return NULL;
    sum_open[sum_depth++] = id;
    Check r = *sum_registration;
    r.paths = NULL;
    r.status = NL_CHECK_OK;
    unsigned char *const outer = sum_marks; const size_t size = sum_marks_size;
    sum_marks = NULL;
    const bool ok = check_definition(&r, id);
    sum_marks = outer; sum_marks_size = size;
    --sum_depth;
    if (!ok) sum_drop(name);
    return ok ? sum_find(name) : NULL;
}
/* A result that is a parameter, or its quotient or remainder by a positive
 * constant, one after the other. The definition proved every operation. */
#define SUM_STEPS 8
typedef struct SumFormula { bool known; size_t parameter, count; struct { bool remainder; uint64_t by; } step[SUM_STEPS]; } SumFormula;
typedef struct { NLSourceSpan name; SumFormula value; } SumLocal;
static bool sum_text_is(const char *t, NLSourceSpan a, const char *name)
{
    return a.end_byte - a.start_byte == strlen(name) && !memcmp(t + a.start_byte, name, strlen(name));
}
static SumFormula sum_read_formula(Check *, const NLFunctionEntry *, const char *, const NLSyntaxNode *, const SumLocal *, size_t, size_t);
static SumFormula sum_block_formula(Check *check, const NLFunctionEntry *f, const char *t, const NLSyntaxView *b, size_t depth)
{
    SumLocal local[32]; size_t n = 0;
    for (const NLSyntaxNode *i = b->data.block.items; i; i = nl_syntax_next_argument(i)) {
        const NLSyntaxView *v = nl_syntax_node_view(i);
        if (v->kind == NL_SYNTAX_RETURN)
            return v->data.statement.expression ? sum_read_formula(check, f, t, v->data.statement.expression, local, n, depth) : (SumFormula){0};
        if (v->kind != NL_SYNTAX_BINDING || n == 32) return (SumFormula){0};
        const SumFormula value = sum_read_formula(check, f, t, v->data.binding.initializer, local, n, depth);
        local[n++] = (SumLocal){v->data.binding.name, value};
    }
    return b->data.block.tail ? sum_read_formula(check, f, t, b->data.block.tail, local, n, depth) : (SumFormula){0};
}
static bool sum_unsigned(const NLSemanticContext *c, NLTypeId type)
{
    const NLIntegerType *k = checked_integer(c, type);
    return k && !nl_integer_sign(k) && nl_integer_representation(k);
}
static SumFormula sum_read_formula(Check *check, const NLFunctionEntry *f, const char *t, const NLSyntaxNode *node, const SumLocal *local, size_t n, size_t depth)
{
    const NLSyntaxView *v = nl_syntax_node_view(node);
    SumFormula none = {0};
    if (depth > 16) return none;
    if (v->kind == NL_SYNTAX_EXPR_NAME) {
        const NLSourceSpan a = v->data.name;
        for (size_t i = n; i--;)
            if (local[i].name.end_byte - local[i].name.start_byte == a.end_byte - a.start_byte && !memcmp(t + local[i].name.start_byte, t + a.start_byte, a.end_byte - a.start_byte))
                return local[i].value;
        for (size_t i = 0; i < f->count; ++i)
            if (sum_text_is(t, a, f->body->parameter_names[i]) && f->parameters[i] == f->result && sum_unsigned(check->context, f->result))
                return (SumFormula){.known = true, .parameter = i};
        return none;
    }
    if (v->kind == NL_SYNTAX_USIZE_DIVISION || v->kind == NL_SYNTAX_USIZE_REMAINDER) {
        SumFormula l = sum_read_formula(check, f, t, v->data.equality.left, local, n, depth + 1);
        const NLSyntaxView *r = nl_syntax_node_view(v->data.equality.right);
        const NLSourceSpan d = r->kind == NL_SYNTAX_USIZE_LITERAL ? r->data.usize_digits : r->kind == NL_SYNTAX_INTEGER_LITERAL && !r->data.integer_literal.negative ? r->data.integer_literal.digits : (NLSourceSpan){0};
        if (!l.known || d.end_byte <= d.start_byte || d.end_byte - d.start_byte > 20 || l.count == SUM_STEPS) return none;
        char digits[24] = {0}; memcpy(digits, t + d.start_byte, d.end_byte - d.start_byte);
        l.step[l.count].remainder = v->kind == NL_SYNTAX_USIZE_REMAINDER;
        l.step[l.count].by = strtoull(digits, NULL, 10);
        return l.step[l.count++].by ? l : none;
    }
    if (v->kind == NL_SYNTAX_BLOCK && !n) return sum_block_formula(check, f, t, v, depth + 1);
    return none;
}
/* What the caller knows of the argument, put through the steps. */
static NLValueId sum_apply_formula(Check *check, const SumFormula *f, NLValueId argument, NLTypeId type, const SumShape *shape, NLSourceSpan span)
{
    NLSemanticContext *const c = check->context;
    if (!f->count) return argument;
    const NLIntegerType *k = checked_integer(c, type);
    NLSemanticValueView v = c->values[argument - 1];
    NLIntegerRange x = nl_integer_value_range(k, v, nl_integer_carried_range(v, nl_integer_type_range(k)));
    for (size_t i = 0; i < f->count; ++i) {
        const uint64_t by = f->step[i].by;
        if (!f->step[i].remainder) x = (NLIntegerRange){x.lower / by, x.upper / by};
        else if (x.lower / by == x.upper / by) x = (NLIntegerRange){x.lower % by, x.upper % by};
        else x = (NLIntegerRange){0, by - 1};
    }
    if (shape && shape->known && shape->bounds.present) x = nl_integer_range_intersect(x, (NLIntegerRange){shape->bounds.lower, shape->bounds.upper});
    return new_value(check, (NLSemanticValueView){.type = type, .scalar_known = x.lower == x.upper, .scalar_value = x.lower == x.upper ? x.lower : 0,
        .scalar_bounds = {.present = true, .lower = x.lower, .upper = x.upper}}, span);
}
/* -1: use the body; 0: failed; 1: done */
static int summary_call(Check *check, NLCheckedNodeId id, const NLFunctionEntry *f, const NLCheckedNodeId *arguments)
{
    const char *const level = sum_level(f->name);
    const bool log = getenv("NL_LOG") != NULL;
    if (!getenv("NL_SUM") && !log) return -1;
    NLSemanticContext *const c = check->context;
    const char *why = sum_form(c, f);
    const SumEntry *const e = why ? NULL : sum_demand(view(check, id)->function, f->name);
    if (!why && !e) why = "no-summary";
    if (!why && e->noexit) why = "no-exit";
    for (size_t i = 0; !why && i < f->count; ++i) {
        const NLCheckedNodeView *a = view(check, arguments[i]);
        if (a->result_count != 1) continue;
        const NLSemanticValueView v = sum_carried(c, a->results[0].value);
        if (!sum_borrow(c, v)) continue;
        for (size_t j = 0; j < i; ++j) {
            const NLCheckedNodeView *b = view(check, arguments[j]);
            if (b->result_count != 1) continue;
            const NLSemanticValueView w = sum_carried(c, b->results[0].value);
            if (!sum_borrow(c, w)) continue;
            if (c->types[foreign_carrier(c, f->parameters[i]) - 1].view.access != NL_ACCESS_WRITE &&
                c->types[foreign_carrier(c, f->parameters[j]) - 1].view.access != NL_ACCESS_WRITE) continue;
            const NLSemanticTypeView tv = c->types[foreign_carrier(c, f->parameters[i]) - 1].view, tw = c->types[foreign_carrier(c, f->parameters[j]) - 1].view;
            /* The definition gives two spans of one element type one place. */
            if (tv.kind == NL_TYPE_SPAN && tw.kind == NL_TYPE_SPAN && tv.target == tw.target) continue;
            if (sum_meet(c, v, w)) why = "overlap";
        }
    }
    if (log) fprintf(stderr, "CALL %s %s %s %zu:%zu\n", f->name, why ? why : "summary", check->definition ? "def" : "entry", check->body_function, view(check, id)->span.start_byte);
    if (why || !level) return -1;
    if (getenv("NL_BODY") && *getenv("NL_BODY") == 'o' && check->definition && !check->caller) return -1;
    const NLSourceSpan span = view(check, id)->span;
    for (int act = 0; act < 2; ++act)
        for (size_t i = 0; i < f->count; ++i) {
            const NLCheckedNodeView *a = view(check, arguments[i]);
            if (a->result_count != 1) continue;
            const NLValueId value = a->results[0].value;
            if (level[1] == '1') {
                const NLTypeId carrier = foreign_carrier(c, f->parameters[i]);
                const bool whole = getenv("NL_SPANALL") && c->types[carrier - 1].view.kind == NL_TYPE_SPAN &&
                                   c->types[carrier - 1].view.access == NL_ACCESS_WRITE;
                if (!e->frame[i].changed && !whole) continue;
                const NLSemanticValueView v = sum_carried(c, value);
                if (c->types[v.type - 1].view.kind == NL_TYPE_REF && !v.reference_count &&
                    e->frame[i].count && e->frame[i].count == c->places[v.reference.place - 1].fixed_field_count) {
                    if (!reference_live(check, value, span) ||
                        !sum_forget(check, v.reference.place, &e->frame[i], value, act, span)) return 0;
                    if (act) refresh_sum_bindings(check, v.reference.place);
                    continue;
                }
            }
            if (act && sum_borrow(c, sum_carried(c, value)) && !foreign_effect(check, value, f->parameters[i], span)) return 0;
        }
    view(check, id)->type = f->result;
    if (f->result != nl_semantic_unit_type(c)) {
        const NLTypeId type = f->result;
        const SumFormula *const formula = level[0] == '2' && e->formula->known ? e->formula : NULL;
        const NLValueId r = formula ? sum_apply_formula(check, formula, view(check, arguments[formula->parameter])->results[0].value, type, &e->result, span)
                                    : sum_shaped(check, type, level[0] >= '1' ? &e->result : NULL, span);
        if (!r) return 0;
        view(check, id)->result_count = 1;
        view(check, id)->results[0] = (NLCheckedResult){type, r};
    }
    return 1;
}

'''
s=s.replace(A,new+A)
B='''    if (!(function.body != NULL
              ? run_body('''
assert s.count(B)==1
s=s.replace(B,'''    const int summed = function.body && !function.body->foreign
                           ? summary_call(check, id, &function, arguments) : -1;
    if (!summed) return 0;
    if (summed < 0 && function.body && !function.body->foreign) {
        const char *const bodies = getenv("NL_BODY");
        if (getenv("NL_LOG")) fprintf(stderr, "BODY %s %s\\n", function.name, check->definition ? "def" : "entry");
        /* none: no body of another function. one: only from a definition itself. */
        if (bodies && (*bodies == 'n' || check->caller)) {
            fail(check, NL_CHECK_ANALYSIS_PRECISION_LIMIT, syntax->span, "SUMMARY-NO-BODY", "the summary does not cover this call");
            return 0;
        }
    }
    if (!(summed > 0 ? true : function.body != NULL
              ? run_body(''')
C='''    if (!function_block(&definition, nl_syntax_node_view(nl_syntax_tree_root(
                                         function.body->syntax))) ||'''
assert s.count(C)==1
s=s.replace(C,'''    SumBefore before[NL_SEMANTIC_MAX_PARAMETERS] = {{0}};
    for (size_t i = 0; i < function.count; ++i)
        sum_before(c, sum_root(c, values[i]), &before[i]);
    char *const sum_name = strdup(function.name);
    unsigned char *const outer_marks = sum_marks; const size_t outer_size = sum_marks_size;
    sum_marks_size = c->place_count + 1; sum_marks = calloc(sum_marks_size, 1);
    const size_t sum_params = function.count;
'''+C)
D='''    if (relay) {
        /* The formal is an opaque symbolic value.'''
assert s.count(D)==1
s=s.replace(D,'''    {
        c = definition.context;
        SumEntry e = {.name = sum_name};
        e.noexit = definition.terminated && nl_control_exits_count(definition.artifact->exits) == 0;
        const NLCheckedNodeView *root = view(&definition, definition.artifact->root);
        const NLValueId r = definition.terminated ? definition.returned.value : root->result_count ? root->results[0].value : 0;
        sum_record_shape(c, r, &e.result, 0);
        for (size_t i = 0; i < sum_params; ++i)
            sum_after(c, sum_root(c, values[i]), &before[i], &e.frame[i], false, sum_name);
        sum_marks = outer_marks; sum_marks_size = outer_size;
        e.formula = calloc(1, sizeof(*e.formula));
        {
            const NLFunctionEntry *fe = &c->functions[function_id - 1];
            const NLSyntaxView *b = nl_syntax_node_view(nl_syntax_tree_root(fe->body->syntax));
            if (fe->result) {
                NLSourceView text;
                if (nl_source_view(fe->body->source, (NLSourceSpan){0, b->span.end_byte}, &text))
                    *e.formula = sum_block_formula(&definition, fe, (const char *)text.bytes, b, 0);
            }
        }
        SumEntry *old = definition.paths ? (SumEntry *)sum_find(sum_name) : NULL;
        if (definition.paths) e.result.known = false;
        if (old) {
            old->noexit &= e.noexit;
            for (size_t i = 0; i < sum_params; ++i)
                if (e.frame[i].changed) { old->frame[i].changed = true; old->frame[i].count = 0; }
        } else {
        sum_entries = realloc(sum_entries, (sum_count + 1) * sizeof(*sum_entries));
        sum_entries[sum_count++] = e; }
    }
'''+D)
F='''    for (size_t pass = 0; pass < 2; ++pass)
        for (size_t i = 0; i < total; ++i) {
            const FunctionDeclaration *d = &declarations[i];
            if ((d->syntax == five_writer ||'''
assert s.count(F)==1
s=s.replace(F,'    sum_registration = &check;\n'+F)
G='''    check.source = nl_syntax_tree_source(inputs[0]);
    input = 0;
    if (!host(&check, nl_sem_validate(check.context), (NLSourceSpan){0}) ||'''
assert s.count(G)==1
s=s.replace(G,'    sum_registration = NULL;\n'+G)
s=s.replace('            if (!check_definition(&check, d->function)) {','            if (getenv("NL_SUM") && sum_find(check.context->functions[d->function - 1].name)) continue;\n            if (!check_definition(&check, d->function)) {')
H='''static bool conflicts(Check *check, NLPlaceId place, PlaceUse use,
                      NLValueId except, NLSourceSpan span)
{'''
assert s.count(H)==1
s=s.replace(H,'''/* EXPERIMENT #2567: every place that an operation of the definition under check
 * changed or ended on the way, whatever it holds at the exit. */
static unsigned char *sum_marks; static size_t sum_marks_size;
'''+H+'''
    if (sum_marks && (use == PLACE_CHANGE || use == PLACE_END) && place < sum_marks_size)
        sum_marks[place] = 1;''')
open(p,'w').write(s)
