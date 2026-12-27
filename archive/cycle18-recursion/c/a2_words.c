#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct entry { char word[32]; int count; };
static int by_count(const void *a, const void *b) {
    const struct entry *x = a, *y = b;
    if (x->count != y->count) return y->count - x->count;
    return strcmp(x->word, y->word);
}
int count_words(const char *text, struct entry *table, int capacity) {
    int used = 0;
    while (*text) {
        char word[32]; int n = 0;
        while (*text && !isalpha((unsigned char)*text)) text++;
        while (isalpha((unsigned char)*text)) { if (n < 31) word[n++] = (char)tolower((unsigned char)*text); text++; }
        if (n == 0) break;
        word[n] = 0;
        int i = 0;
        while (i < used && strcmp(table[i].word, word) != 0) i++;
        if (i == used) { if (used == capacity) return -1; strcpy(table[used].word, word); table[used++].count = 0; }
        table[i].count++;
    }
    qsort(table, (size_t)used, sizeof *table, by_count);
    return used;
}
