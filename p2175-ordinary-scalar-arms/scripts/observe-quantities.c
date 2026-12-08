#include "node_checked.h"
#include "newlang/if_field.h"

#include <stdio.h>
#include <stdlib.h>

static bool observe_arm(const NLCheckedFragment *body, NLCheckedNodeId id,
                        bool known)
{
    NLIfReturnView view;
    CHECK(nl_checked_if_return_view(body, id, &view) &&
          nl_checked_if_return_validate(body, id, &view) == NL_CHECK_OK);
    const NLCheckedFragment *normal = nl_checked_if_arm(body, id, view.normal_arm);
    const NLCheckedKind kinds[] = {NL_CHECKED_USIZE_DIVISION,
                                   NL_CHECKED_USIZE_REMAINDER,
                                   NL_CHECKED_USIZE_LESS_THAN};
    const size_t values[] = {5, 3, 0};
    size_t seen = 0;
    for (NLCheckedNodeId n = 1; n <= nl_checked_node_count(normal) && seen < 3;
         ++n) {
        const NLCheckedNodeView *node = nl_checked_node_view(normal, n);
        if (node->kind != kinds[seen])
            continue;
        NLSemanticValueView result;
        CHECK(node->result_count == 1 && node->has_scalar_result &&
              nl_semantic_value_view(nl_checked_context(normal),
                                     node->results[0].value, &result) &&
              node->scalar_result.known == known && result.scalar_known == known &&
              result.scalar_value == (known ? values[seen] : 0));
        printf("%s %s %zu\n", (const char *[]){"/", "%", "<"}[seen],
               result.scalar_known ? "known" : "unknown", result.scalar_value);
        ++seen;
    }
    CHECK(seen == 3);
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
    size_t seen = 0;
    bool verified = true;
    for (NLCheckedNodeId n = 1; n <= nl_checked_node_count(main_body); ++n) {
        const NLCheckedFragment *body = nl_checked_call_body(main_body, n);
        for (NLCheckedNodeId id = 1; id <= nl_checked_node_count(body); ++id) {
            const NLCheckedNodeView *node = nl_checked_node_view(body, id);
            if (node->kind == NL_CHECKED_IF && node->normal_arms == 1) {
                verified = verified && seen < 2 && observe_arm(body, id, seen == 1);
                ++seen;
            }
        }
    }
    node_checked_destroy(&source);
    return verified && seen == 2 ? EXIT_SUCCESS : EXIT_FAILURE;
}
