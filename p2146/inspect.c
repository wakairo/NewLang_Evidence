#include "../source/tests/support/node_checked.h"
#include "newlang/copy_body.h"

static void graph(const NLCheckedFragment *f, const NLSemanticContext *world)
{
    for (NLCheckedNodeId i = 1; i <= nl_checked_node_count(f); ++i) {
        const NLCheckedNodeView *n = nl_checked_node_view(f, i);
        NLSemanticValueView value = {0};
        NLSemanticBindingView binding = {0};
        if (n->result_count)
            nl_semantic_value_view(world, n->results[0].value, &value);
        if (n->symbol)
            nl_semantic_binding_view(world, n->symbol, &binding);
        printf("node=%zu kind=%d type=%zu sym=%zu input=%zu child=%zu next=%zu tail=%zu index=%zu value=%zu use=%d carrier/owner=%d/%zu bound=%zu available=%d ref=%zu/%zu/%zu/%d/%d\n",
               i, n->kind, n->type, n->symbol, n->initializer, n->first_argument,
               n->next_item, n->tail, n->field.index, n->results[0].value, n->value_use,
               value.carrier, value.owner_place, binding.value, binding.availability,
               value.reference.place, value.reference.incarnation, value.reference.scope,
               value.reference.writable, value.reference_count != 0);
    }
}

int main(int argc, char **argv)
{
    TestNode n = {0};
    if (argc != 2 || !node_checked_load(argv[1], &n))
        return 1;
    const NLCheckedFragment *f = nl_checked_call_body(n.entry, nl_checked_root(n.entry));
    graph(f, n.context);
    for (NLCheckedNodeId i = 1; i <= nl_checked_node_count(f); ++i) {
        const NLCheckedFragment *body = nl_checked_call_body(f, i);
        if (!body)
            continue;
        NLCopyBodyView v;
        NLCopyBodyParameters p;
        const bool issued = nl_checked_copy_body_view(f, i, &v) &&
                            nl_checked_copy_body_parameters(f, i, &p);
        printf("call=%zu issued=%d validation=%d\n", i, issued,
               nl_checked_copy_body_validate(f, i, NULL));
        if (!issued)
            continue;
        printf("loan=%zu arg0=%zu formal=%zu events=%zu\n", p.loan, p.arguments[0],
               p.parameters[0], v.event_count);
        graph(body, v.live_exit);
        NLCopyBodyEventView e;
        if (nl_checked_copy_body_event(f, i, 0, &e) && e.before) {
            puts("At Change:");
            graph(body, e.before);
        }
    }
    node_checked_destroy(&n);
    return 0;
}
