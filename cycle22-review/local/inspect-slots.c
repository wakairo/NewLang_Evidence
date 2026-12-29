#include <assert.h>
#include "node_checked.h"

static void show(const NLCheckedFragment *f)
{
    const NLSemanticContext *c = nl_checked_context(f);
    for (NLCheckedNodeId id = 1; id <= nl_checked_node_count(f); ++id) {
        const NLCheckedNodeView *node = nl_checked_node_view(f, id);
        if (node->kind == NL_CHECKED_LOAN_HEADER && node->loan.implicit_local) {
            const NLCheckedLoanPlan *loan = &node->loan;
            NLSemanticPlaceView place;
            NLSemanticTypeView type;
            assert(nl_semantic_place_view(c, loan->place, &place));
            assert(nl_semantic_type_view(c, place.type, &type));
            if (loan->from_ptr) {
                NLSemanticValueView input;
                assert(nl_semantic_value_view(c, node->copied_from, &input));
                assert(input.reference.place == loan->place &&
                       input.reference.incarnation == loan->incarnation);
                printf("pointee loan node=%zu source=%zu token=%zu root=%zu incarnation=%zu scope=%zu\n",
                       id, loan->source, node->copied_from, loan->place,
                       loan->incarnation, loan->scope);
            } else if (type.kind == NL_TYPE_PTR) {
                assert(loan->access == NL_ACCESS_WRITE && !loan->is_exclusive);
                printf("slot loan node=%zu source=%zu slot=%zu incarnation=%zu scope=%zu\n",
                       id, loan->source, loan->place, loan->incarnation, loan->scope);
            }
        } else if (node->kind == NL_CHECKED_REPLACE && node->result_count == 1) {
            NLSemanticTypeView type;
            assert(nl_semantic_type_view(c, node->results[0].type, &type));
            if (type.kind != NL_TYPE_PTR)
                continue;
            NLSemanticValueView old;
            assert(nl_semantic_value_view(c, node->results[0].value, &old));
            printf("replace old node=%zu value=%zu target=%zu incarnation=%zu\n",
                   id, node->results[0].value, old.reference.place, old.reference.incarnation);
        }
    }
}

int main(int argc, char **argv)
{
    if (argc != 2)
        return 2;
    TestNode node = {0};
    if (!node_checked_load(argv[1], &node))
        return 1;
    const NLCheckedFragment *body = nl_checked_call_body(node.entry, nl_checked_root(node.entry));
    assert(body);
    show(body);
    node_checked_destroy(&node);
    return 0;
}
