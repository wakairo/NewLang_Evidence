/* Two lists and one remembered node. Adds to app.c's commands:
 * "m K" moves the first K from active to idle, "q" prints idle,
 * "h K" remembers the first K in active, "x" removes the remembered node in O(1). */
#include "list2.h"
#include <stdio.h>

typedef struct {
    List active;
    List idle;
    Node *kept;
    List *kept_in;
} App;

static void print_list(char name, const List *list)
{
    printf("%c", name);
    for (const Node *node = list->head; node; node = node->next)
        printf(" %d", node->key);
    printf(" |");
    for (const Node *node = list->tail; node; node = node->prev)
        printf(" %d", node->key);
    printf("\n");
}

static void drop(App *app, List *list, Node *node)
{
    if (app->kept == node)
        app->kept = NULL;
    list_remove(list, node);
}

static void serve(void)
{
    App app = {{NULL, NULL}, {NULL, NULL}, NULL, NULL};
    char op;
    while (scanf(" %c", &op) == 1) {
        unsigned char key = 0;
        if ((op == 'a' || op == 'd' || op == 'm' || op == 'h') && scanf("%hhu", &key) != 1)
            break;
        Node *node = op == 'd' || op == 'm' || op == 'h' ? list_find(&app.active, key) : NULL;
        if (op == 'a') {
            printf("a %d\n", list_append(&app.active, key));
        } else if (op == 'd') {
            if (node)
                drop(&app, &app.active, node);
            printf("d %d\n", node != NULL);
        } else if (op == 'm') {
            if (node) {
                list_move(&app.active, &app.idle, node);
                if (app.kept == node)
                    app.kept_in = &app.idle;
            }
            printf("m %d\n", node != NULL);
        } else if (op == 'h') {
            app.kept = node;
            app.kept_in = &app.active;
            printf("h %d\n", node != NULL);
        } else if (op == 'x') {
            int had = app.kept != NULL;
            if (app.kept)
                drop(&app, app.kept_in, app.kept);
            printf("x %d\n", had);
        } else if (op == 'p') {
            print_list('p', &app.active);
        } else if (op == 'q') {
            print_list('q', &app.idle);
        }
    }
    list_clear(&app.active);
    list_clear(&app.idle);
}

int main(void)
{
    serve();
    return 0;
}
