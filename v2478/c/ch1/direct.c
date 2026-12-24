#include "../check.h"
#include <stdlib.h>

typedef struct node {
    struct node *next;
    struct node *prev;
    unsigned char payload;
} Node;

static void run(void)
{
    Node *a = malloc(sizeof *a);
    if (!a)
        return;
    *a = (Node){.next = NULL, .prev = NULL, .payload = 1};
    Node *b = malloc(sizeof *b);
    if (!b) {
        free(a);
        return;
    }
    *b = (Node){.next = NULL, .prev = NULL, .payload = 2};
    Node *c = malloc(sizeof *c);
    if (!c) {
        free(b);
        free(a);
        return;
    }
    *c = (Node){.next = NULL, .prev = NULL, .payload = 3};
    c->next = a->next;
    c->prev = a;
    a->next = c;
    if (c->next)
        c->next->prev = c;
    b->next = a->next;
    b->prev = a;
    a->next = b;
    if (b->next)
        b->next->prev = b;
    CHECK(a->next->payload == 2);
    CHECK(b->next->payload == 3);
    CHECK(c->prev->payload == 2);
    CHECK(b->prev->payload == 1);
    if (b->next)
        b->next->prev = b->prev;
    if (b->prev)
        b->prev->next = b->next;
    b->payload = 5;
    b->next = c->next;
    b->prev = c;
    c->next = b;
    if (b->next)
        b->next->prev = b;
    CHECK(a->next->payload == 3);
    CHECK(c->next->payload == 5);
    CHECK(b->prev->payload == 3);
    CHECK(c->prev->payload == 1);
    CHECK((b->next ? b->next->payload : 0) == 0);
    if (b->next)
        b->next->prev = b->prev;
    if (b->prev)
        b->prev->next = b->next;
    unsigned char seen = b->payload;
    CHECK(seen == 5);
    free(b);
    CHECK(a->next->payload == 3);
    CHECK(c->prev->payload == 1);
    CHECK((c->next ? c->next->payload : 0) == 0);
    free(c);
    free(a);
}

int main(void)
{
    run();
    return 0;
}
