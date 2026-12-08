#include "node_checked.h"
#include "newlang/if_field.h"

#include <stdio.h>
#include <stdlib.h>

static bool observe_arm(const NLCheckedFragment *arm, size_t index, bool known)
{
    const NLSemanticContext *world = nl_checked_context(arm);
    const NLTypeId usize = nl_semantic_core_type(world, NL_TYPE_USIZE);
    const NLTypeId boolean = nl_semantic_core_type(world, NL_TYPE_BOOL);
    const size_t divisor = 4 + index;
    const size_t lhs[] = {23, 23, 23 / divisor};
    const size_t rhs[] = {divisor, divisor, 23 % divisor};
    const size_t values[] = {23 / divisor, 23 % divisor, index};
    const bool right_known[] = {true, true, known};
    const NLCheckedKind kinds[] = {NL_CHECKED_USIZE_DIVISION,
                                   NL_CHECKED_USIZE_REMAINDER,
                                   index == 0 ? NL_CHECKED_USIZE_LESS_THAN
                                              : NL_CHECKED_USIZE_COMPARISON};
    const char *operations[] = {"/", "%", index == 0 ? "<" : ">="};
    size_t seen = 0;
    for (NLCheckedNodeId id = 1; id <= nl_checked_node_count(arm) && seen < 3; ++id) {
        const NLCheckedNodeView *node = nl_checked_node_view(arm, id);
        if (node->kind != kinds[seen])
            continue;
        const NLCheckedNodeId left_id = node->first_argument;
        const NLCheckedNodeView *left = nl_checked_node_view(arm, left_id);
        const NLCheckedNodeId right_id = left ? left->next_argument : 0;
        const NLCheckedNodeView *right = nl_checked_node_view(arm, right_id);
        NLSemanticValueView a, b, result;
        CHECK(left && right && left_id < right_id && right_id < id &&
              node->argument_count == 2 && !right->next_argument &&
              left->type == usize && right->type == usize &&
              node->type == (seen < 2 ? usize : boolean) &&
              left->result_count == 1 && right->result_count == 1 &&
              node->result_count == 1 && node->has_scalar_result &&
              nl_semantic_value_view(world, left->results[0].value, &a) &&
              nl_semantic_value_view(world, right->results[0].value, &b) &&
              nl_semantic_value_view(world, node->results[0].value, &result));
        CHECK(a.scalar_known == known && a.scalar_value == (known ? lhs[seen] : 0) &&
              b.scalar_known == right_known[seen] &&
              b.scalar_value == (right_known[seen] ? rhs[seen] : 0) &&
              result.scalar_known == known && result.scalar_value == (known ? values[seen] : 0) &&
              node->scalar_result.type == node->type &&
              node->scalar_result.known == result.scalar_known &&
              node->scalar_result.value == result.scalar_value);
        printf("arm=%zu op=%s lhs=%zu:%s:%zu rhs=%zu:%s:%zu result=%zu:%s:%zu\n",
               index, operations[seen], (size_t)left->results[0].value,
               known ? "known" : "unknown", a.scalar_value,
               (size_t)right->results[0].value, b.scalar_known ? "known" : "unknown",
               b.scalar_value, (size_t)node->results[0].value,
               known ? "known" : "unknown", result.scalar_value);
        ++seen;
    }
    CHECK(seen == 3);
    return true;
}

static bool observe_invocation(const NLCheckedFragment *body, NLCheckedNodeId id,
                               NLCheckedNodeId call, bool known)
{
    NLIfFieldView proof;
    CHECK(nl_checked_if_field_view(body, id, &proof) &&
          nl_checked_if_field_validate(body, id, &proof) == NL_CHECK_OK);
    printf("call=%zu if=%zu\n", (size_t)call, (size_t)id);
    for (size_t index = 0; index < 2; ++index) {
        const NLCheckedFragment *arm = nl_checked_if_arm(body, id, index);
        const NLCheckedNodeView *root = nl_checked_node_view(arm, nl_checked_root(arm));
        CHECK(arm == proof.arms[index].artifact && root && !root->terminates &&
              proof.arms[index].change_count == (index == 0) && observe_arm(arm, index, known));
    }
    return true;
}

int main(int argc, char **argv)
{
    if (argc != 2)
        return EXIT_FAILURE;
    TestNode source = {0};
    if (!node_checked_load(argv[1], &source)) {
        node_checked_destroy(&source);
        return EXIT_FAILURE;
    }
    const NLCheckedFragment *main_body =
        nl_checked_call_body(source.entry, nl_checked_root(source.entry));
    size_t observed = 0;
    bool verified = true;
    for (NLCheckedNodeId call = 1; call <= nl_checked_node_count(main_body); ++call) {
        const NLCheckedFragment *body = nl_checked_call_body(main_body, call);
        for (NLCheckedNodeId id = 1; id <= nl_checked_node_count(body); ++id) {
            const NLCheckedNodeView *node = nl_checked_node_view(body, id);
            if (node->kind == NL_CHECKED_IF && node->normal_arms == 2) {
                verified = verified && observed < 2 &&
                           observe_invocation(body, id, call, observed == 1);
                ++observed;
            }
        }
    }
    node_checked_destroy(&source);
    return verified && observed == 2 ? EXIT_SUCCESS : EXIT_FAILURE;
}
