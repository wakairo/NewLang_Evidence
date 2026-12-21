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
    NLCheckedNodeId id = 0;
    const NLCheckedFragment *body = first_if_body(&source, &id);
    if (!body)
        return 4;
    NLIfFieldView view;
    bool present = nl_checked_if_field_view(body, id, &view);
    printf("custody=%d view=%d validate=%d\n", nl_h_custody_validate(source.entry),
           present, present ? (int)nl_checked_if_field_validate(body, id, &view) : -1);
    node_checked_destroy(&source);
    return 0;
}
