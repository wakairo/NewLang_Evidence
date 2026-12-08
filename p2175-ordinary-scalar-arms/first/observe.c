#include "node_checked.h"
#include "newlang/if_field.h"

#include <stdio.h>
#include <stdlib.h>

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
    size_t observations = 0;
    for (NLCheckedNodeId call = 1; call <= nl_checked_node_count(main_body);
         ++call) {
        const NLCheckedFragment *body = nl_checked_call_body(main_body, call);
        for (NLCheckedNodeId id = 1; id <= nl_checked_node_count(body); ++id) {
            const NLCheckedNodeView *node = nl_checked_node_view(body, id);
            if (node->kind != NL_CHECKED_IF || node->normal_arms != 1)
                continue;
            NLIfReturnView proof = {0};
            const bool issued = nl_checked_if_return_view(body, id, &proof);
            const int status = issued
                ? (int)nl_checked_if_return_validate(body, id, &proof) : -1;
            printf("call=%zu if=%zu issued=%d status=%d normal=%zu "
                   "normal_type=%zu normal_value=%zu return_type=%zu "
                   "return_value=%zu events=%zu changes=%zu\n",
                   (size_t)call, (size_t)id, (int)issued, status,
                   proof.normal_arm, (size_t)proof.field.result.type,
                   (size_t)proof.field.result.value, (size_t)proof.returned.type,
                   (size_t)proof.returned.value, proof.replay_events,
                   proof.replay_changes);
            ++observations;
        }
    }
    node_checked_destroy(&source);
    return observations ? EXIT_SUCCESS : EXIT_FAILURE;
}
