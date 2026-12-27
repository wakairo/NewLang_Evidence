#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct node { char *atom; struct node *first, *next; };
static void free_node(struct node *n) { while (n) { struct node *next = n->next; free_node(n->first); free(n->atom); free(n); n = next; } }
static struct node *read_node(const char **s) {
    while (isspace((unsigned char)**s)) (*s)++;
    if (**s == 0 || **s == ')') return NULL;
    struct node *n = calloc(1, sizeof *n);
    if (!n) return NULL;
    if (**s == '(') {
        (*s)++;
        struct node **tail = &n->first, *child;
        while ((child = read_node(s))) { *tail = child; tail = &child->next; }
        if (**s != ')') { free_node(n); return NULL; }
        (*s)++;
        return n;
    }
    const char *start = *s;
    while (**s && !isspace((unsigned char)**s) && **s != '(' && **s != ')') (*s)++;
    n->atom = strndup(start, (size_t)(*s - start));
    return n;
}
static void print_node(const struct node *n, int depth, FILE *out) {
    fprintf(out, "%*s", depth * 2, "");
    if (n->atom) { fprintf(out, "%s\n", n->atom); return; }
    fputs("(\n", out);
    for (const struct node *c = n->first; c; c = c->next) print_node(c, depth + 1, out);
    fprintf(out, "%*s)\n", depth * 2, "");
}
bool format(const char *text, FILE *out) {
    struct node *n = read_node(&text);
    if (!n) return false;
    print_node(n, 0, out);
    free_node(n);
    return true;
}
