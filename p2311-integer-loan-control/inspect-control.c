#include "h_origin_internal.h"
#include "node_checked.h"
#include "ordinary_control_internal.h"

static void show(const NLCheckedFragment *f)
{
    if (!f)
        return;
    for (NLCheckedNodeId id = 1; id <= nl_checked_node_count(f); ++id) {
        const NLCheckedNodeView *node = nl_checked_node_view(f, id);
        if (node->kind == NL_CHECKED_LOOP) {
            const NLCheckedFragment *body = nl_checked_loop_body(f, id);
            printf("loop %zu normal %d type %zu results %zu slots %zu breaks %zu continues %zu returns %zu header %d\n",
                   id, !node->terminates, node->type, node->result_count,
                   node->argument_count, node->break_edges, node->continue_edges, node->return_edges,
                   body && body->scalar_loop_header != NULL);
        }
        if (node->kind == NL_CHECKED_LOOP) {
            NLScalarLoopView loop;
            printf("loop-evidence %d\n", nl_control_scalar_loop(f, id, &loop));
        }
        if (node->kind == NL_CHECKED_IF)
            printf("if %zu normals %zu terminates %d\n", id, node->normal_arms, node->terminates);
    }
    for (size_t i = 0; i < f->body_count; ++i)
        show(f->bodies[i]);
    for (size_t i = 0; i < f->arm_count; ++i)
        show(f->arms[i].artifact);
}

int main(int argc, char **argv)
{
    TestNode measured = {0};
    if (argc != 2 || !node_checked_load(argv[1], &measured))
        return 1;
    const int evidence = nl_h_custody_entry_evidence(measured.entry);
    const bool valid = nl_h_custody_validate(measured.entry);
    printf("entry %d custody %d\n", evidence, valid);
    const NLCheckedFragment *body =
        nl_checked_call_body(measured.entry, nl_checked_root(measured.entry));
    NLOrdinaryControlProfile profile;
    const int status = nl_control_profile(body, measured.context, &profile);
    printf("profile %d dedicated %d scoped %d retained %d control %d\n",
           status, profile.dedicated, profile.scoped_loan, profile.retained_loan,
           nl_control_profile_needs_world(profile));
    show(measured.entry);
    node_checked_destroy(&measured);
    return evidence == NL_ENTRY_EVIDENCE_INVALID || !valid;
}
