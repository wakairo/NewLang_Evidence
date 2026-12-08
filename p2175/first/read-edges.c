#include "../support/node_checked.h"
#include "h_origin_internal.h"

static bool package(const NLSemanticContext *world, NLCheckedResult result,
                    size_t depth)
{
    if (!result.value) {
        printf("-");
        return true;
    }
    NLSemanticValueView value;
    CHECK(depth < NL_SEMANTIC_MAX_DEPTH &&
          nl_semantic_value_view(world, result.value, &value) &&
          value.type == result.type);
    if (!value.field_count) {
        if (value.scalar_known)
            printf("%zu", value.scalar_value);
        else
            printf("?");
        return true;
    }
    printf("[");
    for (size_t i = 0; i < value.field_count; ++i) {
        NLAggregateField member;
        if (i)
            printf(",");
        CHECK(nl_semantic_aggregate_field_view(world, result.type, i, &member) &&
              package(world, (NLCheckedResult){member.type, value.fields[i]},
                      depth + 1));
    }
    printf("]");
    return true;
}

static bool arms(const NLCheckedFragment *f, NLCheckedNodeId id, size_t depth)
{
    const NLCheckedNodeView *choice = nl_checked_node_view(f, id);
    printf("choice depth=%zu node=%zu normal=%zu type=%zu terminates=%d\n",
           depth, id, choice->normal_arms, choice->type, choice->terminates);
    for (size_t a = 0; a < 2; ++a) {
        const NLCheckedFragment *arm = nl_checked_if_arm(f, id, a);
        const NLCheckedNodeView *root =
            arm ? nl_checked_node_view(arm, nl_checked_root(arm)) : NULL;
        CHECK(root && root->kind == NL_CHECKED_IF_ARM &&
              nl_checked_context(arm) != nl_checked_context(f));
        const NLCheckedResult actual =
            root->terminates ? root->returned : root->results[0];
        printf("arm=%zu %s package=", a, root->terminates ? "exit" : "normal");
        CHECK(package(nl_checked_context(arm), actual, 0));
        const NLControlExits *exits = nl_checked_control_exits(arm);
        printf(" recorded-exits=%zu\n", nl_control_exits_count(exits));
        for (size_t i = 0; i < nl_control_exits_count(exits); ++i) {
            const NLControlExitView *edge = nl_control_exit_view(exits, i);
            CHECK(edge && edge->state && edge->target && edge->count == 1);
            printf("  exit-kind=%d package=", edge->kind);
            CHECK(package(nl_control_state_context((NLControlState *)edge->state),
                          edge->values[0], 0));
            puts("");
        }
    }
    return true;
}

static bool walk(const NLCheckedFragment *f, size_t depth)
{
    CHECK(depth < NL_SEMANTIC_MAX_DEPTH);
    for (NLCheckedNodeId id = 1; id <= nl_checked_node_count(f); ++id) {
        const NLCheckedNodeView *node = nl_checked_node_view(f, id);
        if (node->kind == NL_CHECKED_IF)
            CHECK(arms(f, id, depth));
        const NLCheckedFragment *body = nl_checked_call_body(f, id);
        if (body)
            CHECK(walk(body, depth + 1));
    }
    return true;
}

int main(int argc, char **argv)
{
    TestNode value = {0};
    const bool good = argc == 2 && node_checked_load(argv[1], &value) &&
                      nl_h_custody_validate(value.entry) && walk(value.entry, 0);
    node_checked_destroy(&value);
    return good ? 0 : 1;
}
