#include "node_checked.h"

static size_t allocation_arm_results(const NLCheckedFragment *fragment)
{
    size_t differences = 0;
    for (NLCheckedNodeId id = 1; id <= nl_checked_node_count(fragment); ++id) {
        const NLCheckedNodeView *match = nl_checked_node_view(fragment, id);
        if (match->kind != NL_CHECKED_MATCH)
            continue;
        const NLCheckedNodeView *trial =
            nl_checked_node_view(fragment, match->initializer);
        if (!trial || trial->kind != NL_CHECKED_TRY_ALLOCATE_ONE)
            continue;
        for (size_t index = 0; index < 2; ++index) {
            const NLCheckedFragment *arm = nl_checked_match_arm(fragment, id, index);
            const NLCheckedNodeView *root = nl_checked_node_view(arm, nl_checked_root(arm));
            const NLCheckedNodeView *block = nl_checked_node_view(arm, root->tail);
            if (!root->terminates && root->result_count == 0 && block->result_count == 0 &&
                root->results[0].type != block->results[0].type) {
                printf("allocation match at byte %zu, %s arm: normal=1, "
                       "count=0/0, arm=(%zu,%zu), block=(%zu,%zu)\n",
                       match->span.start_byte, index ? "Some" : "None",
                       root->results[0].type, root->results[0].value,
                       block->results[0].type, block->results[0].value);
                ++differences;
            }
            differences += allocation_arm_results(arm);
        }
    }
    return differences;
}

int main(int argc, char **argv)
{
    if (argc != 2)
        return 2;
    TestNode checked = {0};
    if (!node_checked_load(argv[1], &checked))
        return 1;
    const NLCheckedFragment *body =
        nl_checked_call_body(checked.entry, nl_checked_root(checked.entry));
    if (!body) {
        node_checked_destroy(&checked);
        return 1;
    }
    printf("unit type = %zu\n", nl_semantic_unit_type(nl_checked_context(body)));
    const size_t differences = allocation_arm_results(body);
    printf("differences = %zu\n", differences);
    node_checked_destroy(&checked);
    return 0;
}
