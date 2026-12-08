#include "node_checked.h"
#include "newlang/if_field.h"

#include <stdio.h>
#include <stdlib.h>

static bool known(const NLSemanticContext *world, NLValueId id, size_t expected)
{
    NLSemanticValueView value;
    return nl_semantic_value_view(world, id, &value) && value.scalar_known &&
           value.scalar_value == expected &&
           value.dependencies == NL_DEPENDENCY_FREE;
}

static bool observe_arm(const NLCheckedFragment *body, NLCheckedNodeId id,
                        const NLIfFieldView *proof, size_t arm_index)
{
    const NLCheckedFragment *arm = nl_checked_if_arm(body, id, arm_index);
    const NLSemanticContext *world = nl_checked_context(arm);
    const NLCheckedNodeView *root = nl_checked_node_view(arm, nl_checked_root(arm));
    const size_t changes = arm_index == 0;
    const size_t current = changes ? 67 : 16;
    const NLIfFieldArm *edge = &proof->arms[arm_index];
    NLSemanticPlaceView rate, trace, station;
    CHECK(arm == edge->artifact && world == edge->world &&
          world != proof->entry && world != proof->post && root &&
          !root->terminates && root->result_count == 1 &&
          root->results[0].type == proof->result.type &&
          known(world, root->results[0].value, 16) &&
          edge->event_count == changes && edge->change_count == changes &&
          nl_semantic_place_view(world, proof->root, &station) &&
          station.incarnation == proof->incarnation &&
          station.fixed_field_count == 2 && proof->index < 2 &&
          station.fixed_fields[proof->index] == proof->child &&
          station.fixed_fields[1 - proof->index] == proof->sibling &&
          nl_semantic_place_view(world, proof->child, &rate) &&
          nl_semantic_place_view(world, proof->sibling, &trace) &&
          rate.incarnation == proof->child_incarnation &&
          known(world, rate.current_value, current) && known(world, trace.current_value, 91));

    size_t closed_loans = 0;
    for (NLCheckedNodeId n = 1; n <= nl_checked_node_count(arm); ++n) {
        const NLCheckedNodeView *operation = nl_checked_node_view(arm, n);
        if (operation->loan.ref_symbol && operation->loan.scope) {
            NLSemanticScopeView scope;
            CHECK(nl_semantic_scope_view(world, operation->loan.scope, &scope) &&
                  !scope.active);
            ++closed_loans;
        }
    }
    CHECK(closed_loans == changes);
    printf("arm=%zu result=16 current=%zu sibling=91 changes=%zu closed_loans=%zu\n",
           arm_index, current, changes, closed_loans);
    if (changes) {
        NLIfFieldEvent change;
        CHECK(nl_checked_if_field_event(body, id, arm_index, 0, &change) &&
              change.change && change.field.parent == proof->root &&
              change.field.child == proof->child &&
              change.field.child_incarnation == proof->child_incarnation &&
              change.field.index == proof->index &&
              change.field.child_fact != rate.current_fact &&
              change.field.child_post_fact == rate.current_fact &&
              known(change.before, change.result, 16) &&
              known(change.before, change.incoming, 67));
        printf("event_getter=1 event_status=%d old=16 installed=67\n",
               (int)nl_checked_if_field_event_validate(body, id, arm_index, 0, &change));
    }
    return true;
}

static bool observe_call(const NLCheckedFragment *caller, NLCheckedNodeId call,
                         const NLCheckedFragment *body, NLCheckedNodeId id,
                         bool choice)
{
    const NLCheckedNodeView *node = nl_checked_node_view(caller, call);
    const NLCheckedNodeView *actual = nl_checked_node_view(caller, node->first_argument);
    CHECK(node->argument_count == 1 && actual && actual->result_count == 1 &&
          known(nl_checked_context(caller), actual->results[0].value, choice));
    NLIfFieldView proof;
    CHECK(nl_checked_if_field_view(body, id, &proof));
    printf("call=%zu if=%zu actual=%d getter=1 status=%d\n", (size_t)call,
           (size_t)id, (int)choice, (int)nl_checked_if_field_validate(body, id, &proof));
    CHECK(proof.arms[0].world != proof.arms[1].world);
    return observe_arm(body, id, &proof, 0) && observe_arm(body, id, &proof, 1);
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
            if (node->kind != NL_CHECKED_IF || node->normal_arms != 2)
                continue;
            verified = verified && observed < 2 &&
                       observe_call(main_body, call, body, id, observed == 0);
            ++observed;
        }
    }
    node_checked_destroy(&source);
    return verified && observed == 2 ? EXIT_SUCCESS : EXIT_FAILURE;
}
