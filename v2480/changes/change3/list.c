#include "list.h"
#include <assert.h>
#include <stdlib.h>

static void link_last(List *list, Node *node)
{
    assert(!list->tail || !list->tail->next);
    node->next = NULL;
    node->prev = list->tail;
    if (list->tail)
        list->tail->next = node;
    else
        list->head = node;
    list->tail = node;
}

static void unlink_node(List *list, Node *node)
{
    assert(node->prev ? node->prev->next == node : list->head == node);
    assert(node->next ? node->next->prev == node : list->tail == node);
    if (node->prev)
        node->prev->next = node->next;
    else
        list->head = node->next;
    if (node->next)
        node->next->prev = node->prev;
    else
        list->tail = node->prev;
}

bool list_append(List *list, unsigned char key)
{
    Node *node = malloc(sizeof *node);
    if (!node)
        return false;
    node->key = key;
    link_last(list, node);
    return true;
}

bool list_insert_after(List *list, Node *node, unsigned char key)
{
    Node *added = malloc(sizeof *added);
    if (!added)
        return false;
    *added = (Node){.next = node->next, .prev = node, .key = key};
    if (node->next)
        node->next->prev = added;
    else
        list->tail = added;
    node->next = added;
    return true;
}

Node *list_find(const List *list, unsigned char key)
{
    Node *node = list->head;
    while (node && node->key != key)
        node = node->next;
    return node;
}

void list_remove(List *list, Node *node)
{
    unlink_node(list, node);
    free(node);
}

size_t list_remove_all(List *list, unsigned char key)
{
    size_t removed = 0;
    Node *node = list->head;
    while (node) {
        Node *next = node->next;
        if (node->key == key) {
            list_remove(list, node);
            ++removed;
        }
        node = next;
    }
    return removed;
}

void list_clear(List *list)
{
    Node *node = list->head;
    while (node) {
        Node *next = node->next;
        free(node);
        node = next;
    }
    list->head = NULL;
    list->tail = NULL;
}
