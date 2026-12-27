#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct trie { struct trie *child[26]; bool word; };
bool add(struct trie *t, const char *word) {
    for (; *word; word++) {
        int c = *word - 'a';
        if (c < 0 || c >= 26) return false;
        if (!t->child[c] && !(t->child[c] = calloc(1, sizeof *t))) return false;
        t = t->child[c];
    }
    t->word = true;
    return true;
}
static int count(const struct trie *t) {
    if (!t) return 0;
    int n = t->word;
    for (int i = 0; i < 26; i++) n += count(t->child[i]);
    return n;
}
int count_prefix(const struct trie *t, const char *prefix) {
    for (; t && *prefix; prefix++) { int c = *prefix - 'a'; if (c < 0 || c >= 26) return 0; t = t->child[c]; }
    return count(t);
}
