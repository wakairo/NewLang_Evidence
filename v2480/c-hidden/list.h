#ifndef LIST_H
#define LIST_H
#include <stdbool.h>
#include <stddef.h>

typedef struct node Node;

typedef struct list List;

/* Returns an empty list, or NULL if allocation fails. */
List *list_new(void);
/* Frees every node and the list itself. */
void list_free(List *list);
/* Walking. Each returns NULL past the end. */
const Node *list_first(const List *list);
const Node *list_last(const List *list);
const Node *list_next(const Node *node);
const Node *list_prev(const Node *node);
unsigned char list_key(const Node *node);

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
#endif
