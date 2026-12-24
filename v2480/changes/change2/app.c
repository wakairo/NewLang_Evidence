/* Reads "a K", "d K", "r K", "p" or "c" per line until end of input and answers each. */
#include "list.h"
#include <stdio.h>

static void print_list(const List *list)
{
    printf("p");
    for (const Node *node = list->head; node; node = node->next)
        printf(" %d", node->key);
    printf(" |");
    for (const Node *node = list->tail; node; node = node->prev)
        printf(" %d", node->key);
    printf("\n");
}

static void serve(void)
{
    List list = {NULL, NULL};
    char op;
    while (scanf(" %c", &op) == 1) {
        unsigned char key = 0;
        if ((op == 'a' || op == 'd' || op == 'r' || op == 'n') && scanf("%hhu", &key) != 1)
            break;
        if (op == 'a') {
            printf("a %d\n", list_append(&list, key));
        } else if (op == 'd') {
            Node *node = list_find(&list, key);
            if (node)
                list_remove(&list, node);
            printf("d %d\n", node != NULL);
        } else if (op == 'r') {
            printf("r %zu\n", list_remove_all(&list, key));
        } else if (op == 'n') {
            printf("n %zu\n", list_count(&list, key));
        } else if (op == 'p') {
            print_list(&list);
        } else if (op == 'c') {
            list_clear(&list);
            printf("c\n");
        }
    }
    list_clear(&list);
}

int main(void)
{
    serve();
    return 0;
}
