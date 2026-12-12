#include "node_checked.h"
#include "newlang/if_field.h"

static bool trace(const char *file) {
    TestNode n = {0};
    CHECK(node_checked_load(file, &n));
    const NLCheckedFragment *f = nl_checked_call_body(n.entry, nl_checked_root(n.entry));
    NLIfReturnView v;
    size_t id;
    for (id = 1; id <= nl_checked_node_count(f); ++id)
        if (nl_checked_if_return_view(f, id, &v)) break;
    CHECK(id <= nl_checked_node_count(f) && v.normal_arm < 2);
    CHECK(nl_checked_if_return_validate(f,id,&v) == NL_CHECK_OK);
    const NLIfFieldView *p=&v.field;
    const NLCheckedNodeView *choice=nl_checked_node_view(f,id);
    CHECK(choice->normal_arms==1 && !choice->terminates && choice->tail==v.replay_root &&
          choice->result_count==1 && choice->results[0].value==p->result.value);
    const NLIfFieldArm *normal=&p->arms[v.normal_arm], *terminal=&p->arms[1-v.normal_arm];
    CHECK(!terminal->event_count && !terminal->change_count &&
          normal->event_count==1 && normal->change_count==1 &&
          v.replay_events==1 && v.replay_changes==1);
    const NLCheckedNodeView *ret=nl_checked_node_view(terminal->artifact,v.return_node);
    CHECK(ret && ret->kind==NL_CHECKED_RETURN && ret->terminates &&
          ret->returned.type==nl_semantic_unit_type(p->entry) && !ret->returned.value);
    NLSemanticPlaceView original, start, other, untouched, post, exit, ended;
    CHECK(nl_semantic_place_view(p->entry,p->root,&original) &&
          original.fixed_fields[p->index]==p->child &&
          original.fixed_fields[1-p->index]==p->sibling &&
          nl_semantic_place_view(p->entry,p->child,&start) &&
          nl_semantic_place_view(p->entry,p->sibling,&other) &&
          nl_semantic_place_view(p->post,p->sibling,&untouched) &&
          nl_semantic_place_view(p->post,p->child,&post) &&
          nl_semantic_place_view(v.return_live,p->child,&exit) &&
          nl_semantic_place_view(v.return_ended,p->root,&ended));
    CHECK(exit.live && !ended.live && start.current_value==exit.current_value &&
          start.current_fact==exit.current_fact && start.current_value==p->result.value &&
          post.incarnation==start.incarnation && post.current_fact!=start.current_fact &&
          other.current_fact==untouched.current_fact && other.current_value==untouched.current_value);
    for (size_t i=0;i<2;++i) {
        const size_t stream = i ? 2 : v.normal_arm;
        const NLCheckedFragment *arm=i?f:normal->artifact;
        const NLSemanticContext *world=i?p->post:normal->world;
        NLIfFieldEvent e;
        CHECK(nl_checked_if_return_event(f,id,stream,0,&e) && e.change &&
              nl_checked_if_return_event_validate(f,id,stream,0,&e)==NL_CHECK_OK);
        CHECK(e.field.parent==p->root && e.field.child==p->child &&
              e.field.child_incarnation==p->child_incarnation &&
              e.field.old_value==start.current_value && e.result==e.field.old_value &&
              e.field.new_value==e.incoming);
        const NLCheckedNodeView *block=nl_checked_node_view(arm,i?v.replay_root:
            nl_checked_node_view(arm,nl_checked_root(arm))->initializer);
        const NLCheckedNodeView *loan=block?nl_checked_node_view(arm,block->tail):NULL;
        NLSemanticScopeView scope;
        CHECK(loan && loan->kind==NL_CHECKED_LOAN_HEADER &&
              loan->loan.place==p->child && loan->loan.body_nonescape_proved &&
              loan->loan.normal_result_forwarded && loan->result_count==1 &&
              loan->results[0].value==e.result &&
              nl_semantic_scope_view(world,loan->loan.scope,&scope) && !scope.active);
        printf(" arm%zu.replace=%zu.loan%zu=closed",stream,e.node,loan->loan.scope);
    }
    NLSemanticValueView old,current,sibling;
    CHECK(nl_semantic_value_view(p->post,p->result.value,&old) && old.scalar_known &&
          nl_semantic_value_view(p->post,post.current_value,&current) && current.scalar_known &&
          nl_semantic_value_view(p->post,untouched.current_value,&sibling) && sibling.scalar_known);
    printf(" normal=%zu root=%zu child=%zu return_node=%zu old=%zu current=%zu sibling=%zu\n",
        v.normal_arm,p->root,p->child,v.return_node,old.scalar_value,current.scalar_value,sibling.scalar_value);
    node_checked_destroy(&n);
    return true;
}
int main(int argc,char**argv) {
    for(int i=1;i<argc;++i) { printf("%s",argv[i]); if(!trace(argv[i]))return 1; }
    return 0;
}
