#include "list.c"
#include "list2.h"

void list_move(List *from, List *to, Node *node)
{
    unlink_node(from, node);
    link_last(to, node);
}
