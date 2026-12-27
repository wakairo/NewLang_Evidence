#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct timer { uint64_t when; void (*run)(void *); void *data; };
struct timers { struct timer list[64]; int count; };
bool timer_add(struct timers *t, uint64_t when, void (*run)(void *), void *data) {
    if (t->count == 64) return false;
    int i = t->count++;
    while (i > 0 && t->list[i - 1].when < when) { t->list[i] = t->list[i - 1]; i--; }
    t->list[i] = (struct timer){ when, run, data };
    return true;
}
void timers_run(struct timers *t, uint64_t now) { while (t->count > 0 && t->list[t->count - 1].when <= now) { struct timer next = t->list[--t->count]; next.run(next.data); } }
