#ifndef LIST_H
#define LIST_H
typedef struct node {
    struct node *next;
    struct node *prev;
    unsigned char payload;
} Node;

Node *node_new(unsigned char payload);
void insert_after(Node *e, Node *pred);
/* Joins e's neighbours. e keeps its own links and stays allocated. */
void unlink_node(Node *e);
/* Unlinks e and returns its payload. The caller still frees e. */
unsigned char evict(Node *e);
/* Moves e, already in the list, after pred and updates its payload. pred != e. */
void requeue(Node *e, Node *pred, unsigned char payload);
#endif
