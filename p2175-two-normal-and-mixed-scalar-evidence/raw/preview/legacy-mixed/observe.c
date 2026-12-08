#include "node_checked.h"
#include "newlang/if_field.h"
#include <stdio.h>
#include <stdlib.h>
int main(int argc, char **argv)
{
    TestNode source = {0};
    if (argc != 2 || !node_checked_load(argv[1], &source)) {
        node_checked_destroy(&source);
        return EXIT_FAILURE;
    }
    const NLCheckedFragment *body = nl_checked_call_body(source.entry, nl_checked_root(source.entry));
    for (NLCheckedNodeId id = 1; id <= nl_checked_node_count(body); ++id) {
        const NLCheckedNodeView *node = nl_checked_node_view(body, id);
        if (node->kind != NL_CHECKED_IF)
            continue;
        NLIfReturnView proof;
        bool found = nl_checked_if_return_view(body, id, &proof);
        printf("if=%zu normals=%zu getter=%d\n", (size_t)id, node->normal_arms, (int)found);
        if (found) {
            NLSemanticTypeView nominal;
            if (!nl_semantic_type_view(proof.field.entry, proof.field.nominal, &nominal))
                return EXIT_FAILURE;
            printf("layout=%d status=%d normal=%zu changes=%zu\n", (int)nominal.layout_known,
                (int)nl_checked_if_return_validate(body, id, &proof), proof.normal_arm, proof.replay_changes);
        }
    }
    node_checked_destroy(&source);
    return EXIT_SUCCESS;
}
