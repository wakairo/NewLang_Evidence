#include "node_checked.h"
#include "h_origin_internal.h"
#include "newlang/if_field.h"

#include <stdio.h>
#include <stdlib.h>

static bool observe(const NLCheckedFragment *body, NLCheckedNodeId id,
                    size_t normals)
{
    if (normals == 1) {
        NLIfReturnView returned;
        if (nl_checked_if_return_view(body, id, &returned))
            printf("return-view=%d normal=%zu events=%zu changes=%zu\n",
                   (int)nl_checked_if_return_validate(body, id, &returned),
                   returned.normal_arm, returned.replay_events, returned.replay_changes);
        else
            puts("return-view=absent");
    } else {
        NLIfFieldView field;
        if (nl_checked_if_field_view(body, id, &field))
            printf("field-view=%d changes=%zu/%zu\n",
                   (int)nl_checked_if_field_validate(body, id, &field),
                   field.arms[0].change_count, field.arms[1].change_count);
        else
            puts("field-view=absent");
    }
    size_t seen = 0;
    for (size_t a = 0; a < 2; ++a) {
        const NLCheckedFragment *arm = nl_checked_if_arm(body, id, a);
        const NLCheckedNodeView *root =
            nl_checked_node_view(arm, nl_checked_root(arm));
        CHECK(root && root->result_count <= 1);
        if (root->terminates)
            continue;
        const NLCheckedResult result = root->result_count
                                           ? root->results[0]
                                           : (NLCheckedResult){.type = root->type};
        const bool owned = nl_h_custody_normal_if_edge(
            body, id, a, arm, nl_checked_context(arm), result);
        printf("normal arm=%zu owner=%d result=%zu/%zu\n", a, (int)owned,
               (size_t)result.type, (size_t)result.value);
        ++seen;
    }
    return seen == normals;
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
    size_t count = 0;
    bool correct = nl_h_custody_validate(source.entry);
    const NLCheckedFragment *caller =
        nl_checked_call_body(source.entry, nl_checked_root(source.entry));
    for (NLCheckedNodeId call = 1; call <= nl_checked_node_count(caller); ++call) {
        const NLCheckedFragment *body = nl_checked_call_body(caller, call);
        for (NLCheckedNodeId id = 1; id <= nl_checked_node_count(body); ++id) {
            const NLCheckedNodeView *node = nl_checked_node_view(body, id);
            if (node->kind != NL_CHECKED_IF)
                continue;
            printf("call=%zu if=%zu normal-edges=%zu\n", (size_t)call, (size_t)id,
                   node->normal_arms);
            correct = observe(body, id, node->normal_arms) && correct;
            ++count;
        }
    }
    node_checked_destroy(&source);
    return correct && count ? EXIT_SUCCESS : EXIT_FAILURE;
}
