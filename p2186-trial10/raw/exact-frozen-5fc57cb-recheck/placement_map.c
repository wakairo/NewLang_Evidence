#include "semantic_internal.h"
#include "h_origin_internal.h"
#include "tests/support/node_checked.h"
#include <stdio.h>

static void visit(const NLCheckedFragment *f, size_t function)
{
    for (size_t i = 0; i < f->count; i++) {
        const NLCheckedNodeView *n = &f->nodes[i];
        if ((n->kind != NL_CHECKED_BINDING && n->kind != NL_CHECKED_RECEIVER) ||
            !n->symbol || n->symbol > f->context->binding_count)
            continue;
        const NLBindingEntry *binding = &f->context->bindings[n->symbol - 1];
        if (binding->name)
            printf("binding\t%zu\t%zu\t%s\t%zu\t%zu\n", function, n->symbol,
                   binding->name, n->span.start_byte, n->span.end_byte);
    }
    for (size_t i = 0; i < f->arm_count; i++)
        visit(f->arms[i].artifact, function);
    for (size_t i = 0; i < f->body_count; i++) {
        const NLCheckedNodeView *call = nl_checked_node_view(f, f->body_calls[i]);
        if (call && call->function)
            visit(f->bodies[i], call->function);
    }
}

int main(int argc, char **argv)
{
    TestNode n = {0};
    if (argc != 2 || !node_checked_load(argv[1], &n))
        return 1;
    if (nl_h_custody_entry_evidence(n.entry) != NL_ENTRY_EVIDENCE_WORLD) {
        node_checked_destroy(&n);
        return 2;
    }
    for (size_t i = 0; i < n.context->function_count; ++i) {
        const NLFunctionEntry *fn = &n.context->functions[i];
        if (fn->body)
            printf("function\t%zu\t%s\n", i + 1, fn->name);
    }
    visit(n.entry, 0);
    node_checked_destroy(&n);
}
