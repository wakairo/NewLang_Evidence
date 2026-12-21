#define main frozen_p2175_main
#include "../tests/p2175/owned.c"
#undef main

int main(int argc, char **argv)
{
    if (argc != 2)
        return 2;
    TestNode source = {0};
    if (!node_checked_load(argv[1], &source))
        return 3;
    const NLCheckedFragment *main_body =
        nl_checked_call_body(source.entry, nl_checked_root(source.entry));
    if (!main_body)
        return 4;
    int found = 0;
    for (NLCheckedNodeId call = 1; call <= nl_checked_node_count(main_body); ++call) {
        const NLCheckedFragment *body = nl_checked_call_body(main_body, call);
        if (!body)
            continue;
        for (NLCheckedNodeId id = 1; id <= nl_checked_node_count(body); ++id) {
            const NLCheckedNodeView *choice = nl_checked_node_view(body, id);
            if (!choice || choice->kind != NL_CHECKED_IF || choice->normal_arms)
                continue;
            NLIfFieldView view;
            const bool issued = nl_checked_if_field_view(body, id, &view);
            const NLCheckedFragment *left = nl_checked_if_arm(body, id, 0);
            const NLCheckedFragment *right = nl_checked_if_arm(body, id, 1);
            printf("call=%zu id=%zu body_exits=%zu left_exits=%zu right_exits=%zu view=%d validate=%d\n",
                   (size_t)call, (size_t)id,
                   nl_control_exits_count(nl_checked_control_exits(body)),
                   nl_control_exits_count(nl_checked_control_exits(left)),
                   nl_control_exits_count(nl_checked_control_exits(right)),
                   issued, issued ? (int)nl_checked_if_field_validate(body, id, &view) : -1);
            ++found;
        }
    }
    node_checked_destroy(&source);
    return found == 2 ? 0 : 5;
}
