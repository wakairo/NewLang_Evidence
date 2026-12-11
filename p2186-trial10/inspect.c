#include "semantic_internal.h"
#include "tests/support/node_checked.h"

static void walk(const NLCheckedFragment *f, unsigned d) {
    printf("%u body=%p root=%zu nodes=%zu exits=%zu arms=%zu calls=%zu\n", d,
           (void *)f->body_owner, f->root, f->count, nl_control_exits_count(f->exits),
           f->arm_count, f->body_count);
    for (size_t i=0; i<f->count; i++) {
        const NLCheckedNodeView *n=&f->nodes[i];
        if (n->kind==NL_CHECKED_IF || n->kind==NL_CHECKED_IF_ARM ||
            n->kind==NL_CHECKED_BLOCK || n->kind==NL_CHECKED_RETURN ||
            n->kind==NL_CHECKED_STATEMENT) {
            NLSourceView snippet={0};
            (void)nl_source_view(f->source,n->span,&snippet);
            printf(" %zu kind=%d t=%zu term=%d result=%zu init=%zu normal=%zu first=%zu items=%zu next_i=%zu tail=%zu text=%.28s\n",
                   i+1,n->kind,n->type,n->terminates,n->result_count,n->initializer,
                   (size_t)n->normal_arms,n->first_item,n->item_count,n->next_item,n->tail,
                   snippet.bytes ? (const char *)snippet.bytes : "");
        }
    }
    for(size_t i=0;i<f->arm_count;i++) walk(f->arms[i].artifact,d+1);
    for(size_t i=0;i<f->body_count;i++) walk(f->bodies[i],d+1);
}
int main(int argc,char**argv) {
    TestNode n={0};
    if (argc!=2 || !node_checked_load(argv[1],&n)) return 1;
    walk(n.entry,0);
    node_checked_destroy(&n);
}
