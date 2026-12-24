#ifndef LIST_H
#define LIST_H
typedef struct node {
    struct node *next;
    struct node *prev;
    unsigned char payload;
} Node;

Node *node_new(unsigned char payload);
void insert_after(Node *e, Node *pred);
/* Joins e's neighbours and frees e. */
void remove_node(Node *e);
/* Removes and frees e. Returns its payload. */
unsigned char evict(Node *e);
#endif
