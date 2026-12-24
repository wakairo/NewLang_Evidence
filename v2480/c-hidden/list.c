#include "list.h"
#include <assert.h>
#include <stdlib.h>

struct node {
    Node *next;
    Node *prev;
    unsigned char key;
};

struct list {
    Node *head;
    Node *tail;
};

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

List *list_new(void)
{
    List *list = malloc(sizeof *list);
    if (list)
        *list = (List){NULL, NULL};
    return list;
}

void list_free(List *list)
{
    list_clear(list);
    free(list);
}

const Node *list_first(const List *list)
{
    return list->head;
}

const Node *list_last(const List *list)
{
    return list->tail;
}

const Node *list_next(const Node *node)
{
    return node->next;
}

const Node *list_prev(const Node *node)
{
    return node->prev;
}

unsigned char list_key(const Node *node)
{
    return node->key;
}
