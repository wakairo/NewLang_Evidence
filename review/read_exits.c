#include <stdio.h>
#include <stdlib.h>
#include "h_origin_internal.h"
#include "node_checked.h"

static void inspect(const NLCheckedFragment *body, unsigned depth)
{
    if (!body)
        return;
    for (NLCheckedNodeId id = 1; id <= nl_checked_node_count(body); ++id) {
        for (size_t i = 0; i < 2; ++i) {
            const NLCheckedFragment *arm = nl_checked_if_arm(body, id, i);
            if (!arm)
                continue;
            size_t count = nl_control_exits_count(nl_checked_control_exits(arm));
            if (count) {
                size_t first = 0;
                bool ok = nl_h_custody_arm_exit_projection(body, id, i, arm, &first);
                printf("depth=%u node=%zu arm=%zu parent=%zu count=%zu projected=%d first=%zu\n",
                       depth, (size_t)id, i,
                       nl_control_exits_count(nl_checked_control_exits(body)),
                       count, ok, first);
            }
            inspect(arm, depth + 1);
        }
        inspect(nl_checked_call_body(body, id), depth + 1);
    }
}

int main(int argc, char **argv)
{
    TestNode program = {0};
    if (argc != 2 || !node_checked_load(argv[1], &program))
        return EXIT_FAILURE;
    inspect(program.entry, 0);
    node_checked_destroy(&program);
    return EXIT_SUCCESS;
}
