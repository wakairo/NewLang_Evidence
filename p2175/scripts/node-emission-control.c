#include "tests/support/node_checked.h"
#include "newlang/checked_c_node.h"

#include <stdlib.h>

static bool refuses_without_output(const char *path)
{
    TestNode unit = {0};
    CHECK(node_checked_load(path, &unit));
    char *output = NULL;
    size_t length = 19;
    CHECK(nl_checked_c_node(unit.entry, &output, &length) ==
          NL_NODE_C_UNSUPPORTED);
    CHECK(!output && length == 19);
    node_checked_destroy(&unit);
    return true;
}

int main(int argc, char **argv)
{
    for (int i = 1; i < argc; ++i)
        if (!refuses_without_output(argv[i]))
            return EXIT_FAILURE;
    printf("%d genuine CHECK artifacts refused without touching output\n",
           argc - 1);
    return EXIT_SUCCESS;
}
