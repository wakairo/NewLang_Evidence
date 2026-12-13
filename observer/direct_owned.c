#include "node_checked.h"

static bool scalar(const NLSemanticContext *context, NLValueId id,
                   size_t expected)
{
    NLSemanticValueView value;
    return nl_semantic_value_view(context, id, &value) &&
           value.type == nl_semantic_core_type(context, NL_TYPE_U8) &&
           value.scalar_known && value.scalar_value == expected &&
           value.dependencies == NL_DEPENDENCY_FREE &&
           value.value_dependency_count == 0;
}

static const NLCheckedNodeView *node(const NLCheckedFragment *fragment,
                                    NLCheckedNodeId id)
{
    return nl_checked_node_view(fragment, id);
}

static bool observe(const TestNode *input)
{
    const NLCheckedFragment *fragment =
        nl_checked_call_body(input->entry, nl_checked_root(input->entry));
    CHECK(fragment);
    const NLSemanticContext *context = nl_checked_context(fragment);
    const NLCheckedNodeView *loan = NULL, *replace = NULL;
    const NLCheckedNodeView *current = NULL, *sibling = NULL;
    NLCheckedNodeId loan_id = 0, replace_id = 0;
    for (NLCheckedNodeId id = 1; id <= nl_checked_node_count(fragment); ++id) {
        const NLCheckedNodeView *view = node(fragment, id);
        CHECK(view);
        if (view->kind == NL_CHECKED_LOAN_HEADER) {
            CHECK(!loan);
            loan = view;
            loan_id = id;
        }
        if (view->kind == NL_CHECKED_REPLACE) {
            CHECK(!replace);
            replace = view;
            replace_id = id;
        }
        if (view->kind == NL_CHECKED_FIELD_READ) {
            const NLCheckedNodeView **target =
                view->field.index == 0 ? &current : &sibling;
            CHECK(!*target && id > loan_id && loan_id);
            *target = view;
        }
    }
    CHECK(loan && replace && current && sibling);
    const NLCheckedField field = replace->field;
    const NLCheckedNodeView *body = node(fragment, loan->initializer);
    CHECK(body && body->kind == NL_CHECKED_BLOCK && body->item_count == 1);
    const NLCheckedNodeView *local = node(fragment, body->first_item);
    const NLCheckedNodeView *tail = node(fragment, body->tail);
    CHECK(local && local->kind == NL_CHECKED_BINDING &&
          local->initializer == replace_id && tail &&
          tail->kind == NL_CHECKED_IDENTIFIER && tail->symbol == local->symbol &&
          tail->value_use == NL_VALUE_COPIED);
    const NLCheckedNodeView *reference = node(fragment, replace->first_argument);
    CHECK(reference && reference->kind == NL_CHECKED_IDENTIFIER &&
          reference->symbol == loan->loan.ref_symbol);
    NLSemanticScopeView scope;
    CHECK(field.present && field.dependency_compatible && field.index == 0 &&
          field.parent != 0 && field.child != 0 &&
          loan->field.parent == field.parent &&
          loan->field.parent_incarnation == field.parent_incarnation &&
          loan->loan.place == field.child &&
          loan->loan.incarnation == field.child_incarnation &&
          loan->loan.body_nonescape_proved && loan->loan.normal_result_forwarded &&
          nl_semantic_scope_view(context, loan->loan.scope, &scope) &&
          !scope.active && field.child_fact != field.child_post_fact &&
          field.parent_fact != field.parent_post_fact);
    CHECK(replace->result_count == 1 && tail->result_count == 1 &&
          loan->result_count == 1 && replace->results[0].value == field.old_value &&
          scalar(context, tail->results[0].value, 39) &&
          scalar(context, loan->results[0].value, 39) &&
          scalar(context, field.old_value, 39) &&
          scalar(context, field.new_value, 171));
    CHECK(current->field.child == field.child &&
          current->field.child_incarnation == field.child_incarnation &&
          current->field.child_fact == field.child_post_fact &&
          scalar(context, current->results[0].value, 171) &&
          sibling->field.parent == field.parent &&
          sibling->field.parent_incarnation == field.parent_incarnation &&
          sibling->field.index == 1 && sibling->field.child != field.child &&
          scalar(context, sibling->results[0].value, 226));
    const NLCheckedNodeView *outer = NULL, *copied = NULL;
    for (NLCheckedNodeId id = loan_id + 1;
         id <= nl_checked_node_count(fragment); ++id) {
        const NLCheckedNodeView *view = node(fragment, id);
        if (view->kind == NL_CHECKED_BINDING && view->initializer == loan_id)
            outer = view;
        if (outer && view->kind == NL_CHECKED_IDENTIFIER &&
            view->symbol == outer->symbol && view->value_use == NL_VALUE_COPIED)
            copied = view;
    }
    CHECK(outer && copied && copied->result_count == 1 &&
          scalar(context, copied->results[0].value, 39));
    printf("owned direct replace count=1 index=0 old=39 current=171 sibling=226 "
           "loan-closed=yes displaced-copy-id=%zu\n", field.old_value);
    return true;
}

int main(int argc, char **argv)
{
    if (argc != 2)
        return 2;
    TestNode input = {0};
    const bool ok = node_checked_load(argv[1], &input) && observe(&input);
    node_checked_destroy(&input);
    return ok ? 0 : 1;
}
