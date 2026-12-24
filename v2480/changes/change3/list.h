#ifndef LIST_H
#define LIST_H
#include <stdbool.h>
#include <stddef.h>

typedef struct node {
    struct node *next;
    struct node *prev;
    unsigned char key;
} Node;

/* Start with {NULL, NULL}. Read the links to walk; only list.c writes them. */
typedef struct {
    Node *head;
    Node *tail;
} List;

/* Appends a new node. On allocation failure returns false and leaves the list unchanged. */
bool list_append(List *list, unsigned char key);
/* Returns the first node with this key, or NULL. The list still owns it. */
Node *list_find(const List *list, unsigned char key);
/* Unlinks and frees node, which must be in list. No pointer to it may be used afterwards. */
void list_remove(List *list, Node *node);
/* Removes and frees every node with this key. Returns how many. */
size_t list_remove_all(List *list, unsigned char key);
/* Frees every node, first to last. The list is empty afterwards and can be reused. */
void list_clear(List *list);
/* Adds a new node right after node, which must be in list. On allocation failure returns
 * false and leaves the list unchanged. O(1). */
bool list_insert_after(List *list, Node *node, unsigned char key);
#endif
