#include "src/h_origin_internal.h"
#include "src/semantic_internal.h"
#include "tests/support/node_checked.h"

#include <stdlib.h>
#include <string.h>

static bool product_values(const NLSemanticContext *world, NLValueId id,
                           size_t a, size_t b)
{
    NLSemanticValueView v, x, y;
    CHECK(nl_semantic_value_view(world, id, &v) && v.field_count == 2 &&
          nl_semantic_value_view(world, v.fields[0], &x) &&
          nl_semantic_value_view(world, v.fields[1], &y) &&
          x.scalar_known && y.scalar_known && x.scalar_value == a &&
          y.scalar_value == b);
    return true;
}

static bool scalar_value(const NLSemanticContext *world, NLValueId id,
                         size_t expected)
{
    NLSemanticValueView v;
    CHECK(nl_semantic_value_view(world, id, &v) && v.scalar_known &&
          v.scalar_value == expected);
    return true;
}

static bool verify(const char *path, size_t selected, size_t index,
                   size_t actual[2][2], size_t next)
{
    TestNode n = {0};
    CHECK(node_checked_load(path, &n));
    const NLCheckedFragment *caller =
        nl_checked_call_body(n.entry, nl_checked_root(n.entry));
    const NLSemanticContext *world = nl_checked_context(caller);
    CHECK(caller && world && nl_checked_proof_class(n.entry) ==
                                 NL_CHECKED_MACHINE_PROVED &&
          nl_fixed_validate(world) == NL_CHECK_OK);

    NLCheckedNodeId call_id = 0;
    size_t calls = 0;
    for (NLCheckedNodeId i = 1; i <= nl_checked_node_count(caller); ++i) {
        const NLCheckedNodeView *v = nl_checked_node_view(caller, i);
        if (v->kind == NL_CHECKED_REGISTERED_CALL &&
            v->argument_count == 2) {
            call_id = i;
            ++calls;
        }
    }
    CHECK(calls == 1 && call_id);
    const NLCheckedNodeView *call = nl_checked_node_view(caller, call_id);
    const NLCheckedFragment *body = nl_h_custody_observe_body(caller, call_id);
    CHECK(body && nl_checked_context(body) == world);

    NLSymbolId first = nl_h_custody_exact_formals(caller, call_id);
    CHECK(first && call->result_count == 1);
    NLCheckedNodeId arg_id = call->first_argument;
    NLPlaceId formal_places[2];
    NLIncarnationId formal_incarnations[2];
    NLSymbolId source_symbols[2];
    NLTypeId product_type = 0;
    for (size_t i = 0; i < 2; ++i) {
        const NLCheckedNodeView *arg = nl_checked_node_view(caller, arg_id);
        NLSemanticBindingView formal, source;
        NLSemanticPlaceView place, source_place;
        CHECK(arg && arg->kind == NL_CHECKED_IDENTIFIER &&
              arg->value_use == NL_VALUE_COPIED && arg->result_count == 1 &&
              arg->parameter_type == arg->type &&
              nl_semantic_binding_view(world, first + i, &formal) &&
              nl_semantic_binding_view(world, arg->symbol, &source) &&
              nl_semantic_place_view(world, formal.place, &place) &&
              nl_semantic_place_view(world, source.place, &source_place) &&
              formal.type == arg->type && source.type == formal.type &&
              formal.place != source.place && place.independent_root &&
              source_place.independent_root && place.incarnation);
        if (i == 0) product_type = formal.type;
        CHECK(formal.type == product_type &&
              product_values(world, arg->results[0].value,
                             actual[i][0], actual[i][1]));
        size_t post[2] = {actual[i][0], actual[i][1]};
        if (i == selected) post[index] = next;
        CHECK(product_values(world, formal.value, post[0], post[1]) &&
              product_values(world, source.value,
                             actual[i][0], actual[i][1]));
        formal_places[i] = formal.place;
        formal_incarnations[i] = place.incarnation;
        source_symbols[i] = arg->symbol;
        arg_id = arg->next_argument;
    }
    CHECK(!arg_id && formal_places[0] != formal_places[1] &&
          formal_incarnations[0] != formal_incarnations[1]);
    if (actual[0][0] == actual[1][0] &&
        actual[0][1] == actual[1][1])
        CHECK(source_symbols[0] == source_symbols[1]);
    else
        CHECK(source_symbols[0] != source_symbols[1]);

    size_t loans = 0, writes = 0;
    for (NLCheckedNodeId i = 1; i <= nl_checked_node_count(body); ++i) {
        const NLCheckedNodeView *v = nl_checked_node_view(body, i);
        if (v->kind == NL_CHECKED_LOAN_HEADER) {
            NLSemanticScopeView scope;
            CHECK(v->loan.body_nonescape_proved &&
                  nl_semantic_scope_view(world, v->loan.scope, &scope) &&
                  !scope.active);
            ++loans;
        }
        if (v->kind == NL_CHECKED_REPLACE) {
            CHECK(v->field.present && v->field.index == index &&
                  v->field.parent == formal_places[selected] &&
                  v->result_count == 1 &&
                  v->results[0].value == v->field.old_value &&
                  scalar_value(world, v->field.old_value,
                               actual[selected][index]) &&
                  scalar_value(world, v->field.new_value, next) &&
                  v->field.parent_incarnation ==
                      formal_incarnations[selected] &&
                  v->field.child && v->field.child != v->field.parent &&
                  v->field.child_incarnation &&
                  v->field.parent_fact && v->field.child_fact &&
                  v->field.parent_post_fact &&
                  v->field.child_post_fact &&
                  v->field.parent_fact != v->field.parent_post_fact &&
                  v->field.child_fact != v->field.child_post_fact);
            ++writes;
        }
    }
    CHECK(loans == 1 && writes == 1);
    const NLCheckedNodeView *root =
        nl_checked_node_view(body, nl_checked_root(body));
    NLValueId body_value =
        root->terminates ? root->returned.value : root->results[0].value;
    size_t result[2] = {actual[selected][0], actual[selected][1]};
    result[index] = next;
    CHECK(product_values(world, body_value, result[0], result[1]) &&
          product_values(world, call->results[0].value,
                         result[0], result[1]));
    printf("owned PASS selected=%zu field=%zu actual0=(%zu,%zu) "
           "actual1=(%zu,%zu) formal_places=(%zu,%zu) "
           "incarnations=(%zu,%zu) result=(%zu,%zu) "
           "one_change=1 closed_loan=1 source_unchanged=1\n",
           selected, index, actual[0][0], actual[0][1],
           actual[1][0], actual[1][1],
           (size_t)formal_places[0], (size_t)formal_places[1],
           (size_t)formal_incarnations[0], (size_t)formal_incarnations[1],
           result[0], result[1]);
    node_checked_destroy(&n);
    return true;
}

int main(int argc, char **argv)
{
    if (argc != 9) return 2;
    size_t v[7];
    for (size_t i = 0; i < 7; ++i) {
        char *end = NULL;
        v[i] = strtoull(argv[i+2], &end, 10);
        if (!end || *end) return 2;
    }
    size_t actual[2][2] = {{v[2], v[3]}, {v[4], v[5]}};
    return verify(argv[1], v[0], v[1], actual, v[6]) ? 0 : 1;
}
