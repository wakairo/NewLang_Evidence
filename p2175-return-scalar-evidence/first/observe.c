#include "node_checked.h"
#include "newlang/if_field.h"

#include <stdio.h>
#include <stdlib.h>

static bool observe(const NLCheckedFragment *body, NLCheckedNodeId id,
                    size_t normals)
{
    if (normals == 0) {
        NLIfFieldView proof;
        CHECK(nl_checked_if_field_view(body, id, &proof));
        printf("all status=%d result=%zu/%zu",
               (int)nl_checked_if_field_validate(body, id, &proof),
               (size_t)proof.result.type, (size_t)proof.result.value);
        for (size_t arm = 0; arm < 2; ++arm) {
            const NLCheckedFragment *branch = nl_checked_if_arm(body, id, arm);
            const NLCheckedNodeView *root =
                nl_checked_node_view(branch, nl_checked_root(branch));
            CHECK(root && root->terminates && branch == proof.arms[arm].artifact);
            printf(" arm%zu=%zu/%zu events=%zu changes=%zu", arm,
                   (size_t)root->returned.type, (size_t)root->returned.value,
                   proof.arms[arm].event_count, proof.arms[arm].change_count);
        }
        puts("");
    } else {
        NLIfReturnView proof;
        CHECK(nl_checked_if_return_view(body, id, &proof));
        printf("mixed status=%d normal=%zu result=%zu/%zu return=%zu/%zu "
               "events=%zu changes=%zu\n",
               (int)nl_checked_if_return_validate(body, id, &proof),
               proof.normal_arm, (size_t)proof.field.result.type,
               (size_t)proof.field.result.value, (size_t)proof.returned.type,
               (size_t)proof.returned.value, proof.replay_events,
               proof.replay_changes);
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
    size_t observations = 0;
    bool issued = true;
    for (NLCheckedNodeId call = 1; call <= nl_checked_node_count(main_body);
         ++call) {
        const NLCheckedFragment *body = nl_checked_call_body(main_body, call);
        for (NLCheckedNodeId id = 1; id <= nl_checked_node_count(body); ++id) {
            const NLCheckedNodeView *node = nl_checked_node_view(body, id);
            if (node->kind != NL_CHECKED_IF || node->normal_arms > 1)
                continue;
            printf("call=%zu if=%zu ", (size_t)call, (size_t)id);
            issued = observe(body, id, node->normal_arms) && issued;
            ++observations;
        }
    }
    node_checked_destroy(&source);
    return issued && observations ? EXIT_SUCCESS : EXIT_FAILURE;
}
