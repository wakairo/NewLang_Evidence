#include "list.h"
#include <stdlib.h>

Node *node_new(unsigned char payload)
{
    Node *e = malloc(sizeof *e);
    if (e)
        *e = (Node){.next = NULL, .prev = NULL, .payload = payload};
    return e;
}

static void join(Node *left, Node *right)
{
    if (left)
        left->next = right;
    if (right)
        right->prev = left;
}

void insert_after(Node *e, Node *pred)
{
    Node *after = pred ? pred->next : NULL;
    join(pred, e);
    join(e, after);
}

void remove_node(Node *e)
{
    join(e->prev, e->next);
    free(e);
}

unsigned char evict(Node *e)
{
    unsigned char payload = e->payload;
    remove_node(e);
    return payload;
}
