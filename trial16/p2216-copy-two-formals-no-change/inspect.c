#include "src/h_origin_internal.h"
#include "tests/support/node_checked.h"
#include <stdio.h>

static void print_value(const NLSemanticContext *c, NLValueId id)
{
    NLSemanticValueView v;
    if (!id || !nl_semantic_value_view(c, id, &v)) { printf("bad-value=%zu", (size_t)id); return; }
    printf("value=%zu type=%zu carrier=%d owner_place=%zu fields=%zu", (size_t)id, (size_t)v.type, (int)v.carrier, (size_t)v.owner_place, v.field_count);
    for(size_t i=0;i<v.field_count;i++) {
        NLSemanticValueView f;
        if(nl_semantic_value_view(c, v.fields[i], &f)) printf(" [%zu:%zu=%zu]",i,(size_t)v.fields[i],f.scalar_value);
    }
}
static void print_binding(const NLSemanticContext *c, const char *label, NLSymbolId id)
{
    NLSemanticBindingView b;
    NLSemanticPlaceView p;
    if(!nl_semantic_binding_view(c,id,&b) || !nl_semantic_place_view(c,b.place,&p)) {printf("%s invalid symbol=%zu\n",label,(size_t)id);return;}
    printf("%s symbol=%zu available=%d type=%zu place=%zu incarnation=%zu live=%d root=%d fixed_count=%zu current_value=%zu fact=%zu ",label,(size_t)id,(int)b.availability,(size_t)b.type,(size_t)b.place,(size_t)p.incarnation,p.live,p.independent_root,p.fixed_field_count,(size_t)p.current_value,(size_t)p.current_fact);
    print_value(c,b.value);
    puts("");
}
int main(int argc, char **argv)
{
    if (argc!=2) return 2;
    TestNode checked={0};
    if (!node_checked_load(argv[1],&checked)) return 1;
    const NLCheckedFragment *caller=nl_checked_call_body(checked.entry,nl_checked_root(checked.entry));
    const NLSemanticContext *world=nl_checked_context(caller);
    for(NLCheckedNodeId i=1;i<=nl_checked_node_count(caller);i++) {
        const NLCheckedNodeView *n=nl_checked_node_view(caller,i);
        const NLCheckedFragment *body=nl_checked_call_body(caller,i);
        if (!body) continue;
        printf("CALL %zu function=%zu args=%zu result_count=%zu\n", (size_t)i,n->function,n->argument_count,n->result_count);
        NLSymbolId first=nl_h_custody_exact_formals(caller,i);
        for (size_t j=0, a=n->first_argument;j<n->argument_count;j++) {
            const NLCheckedNodeView *v=nl_checked_node_view(caller,a);
            printf("arg %zu node=%zu kind=%d value_use=%d symbol=%zu result=",j,a,(int)v->kind,(int)v->value_use,(size_t)v->symbol);
            print_value(world,v->results[0].value); puts("");
            print_binding(world,"formal",first+j);
            print_binding(world,"source",v->symbol);
            a=v->next_argument;
        }
        const NLCheckedNodeView *root=nl_checked_node_view(body,nl_checked_root(body));
        printf("BODY root=%zu terminates=%d result=", (size_t)nl_checked_root(body),root->terminates);
        print_value(world,root->terminates?root->returned.value:root->results[0].value); puts("");
        for(NLCheckedNodeId j=1;j<=nl_checked_node_count(body);j++) {
            const NLCheckedNodeView *v=nl_checked_node_view(body,j);
            if(v->kind==NL_CHECKED_REPLACE) {
                printf("REPLACE node=%zu index=%zu parent=%zu child=%zu old=%zu new=%zu result=%zu scope?\n",(size_t)j,v->field.index,(size_t)v->field.parent,(size_t)v->field.child,(size_t)v->field.old_value,(size_t)v->field.new_value,(size_t)v->results[0].value);
            }
            if(v->kind==NL_CHECKED_LOAN_HEADER) printf("LOAN node=%zu scope=%zu body_nonescape=%d\n",(size_t)j,(size_t)v->loan.scope,v->loan.body_nonescape_proved);
        }
    }
    node_checked_destroy(&checked);
    return 0;
}
