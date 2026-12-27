#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct tree { int key; struct tree *left, *right; };
bool insert(struct tree **root, int key) {
    while (*root) { if (key == (*root)->key) return true; root = key < (*root)->key ? &(*root)->left : &(*root)->right; }
    *root = calloc(1, sizeof **root);
    if (!*root) return false;
    (*root)->key = key;
    return true;
}
bool contains(const struct tree *t, int key) { while (t && t->key != key) t = key < t->key ? t->left : t->right; return t != NULL; }
void print_tree(const struct tree *t, FILE *out) { if (!t) return; print_tree(t->left, out); fprintf(out, "%d\n", t->key); print_tree(t->right, out); }
void free_tree(struct tree *t) { if (!t) return; free_tree(t->left); free_tree(t->right); free(t); }
