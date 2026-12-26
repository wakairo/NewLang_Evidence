#include "prod.h"
#include "use.h"
#undef len
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>
static int stops(void (*f)(void)) { fflush(stdout); pid_t p = fork(); if (!p) { f(); _exit(0); } int s; waitpid(p, &s, 0); return WIFSIGNALED(s) && WTERMSIG(s) == SIGABRT; }
static uint8_t buf[8] = {1, 2, 3, 4, 5, 6, 7, 8};
static void overlap(void) { copy(buf, 4, buf + 3, 4); }
static void same(void) { copy(buf, 4, buf, 4); }
static void apart(void) { copy(buf, 4, buf + 4, 4); }
static void empty(void) { copy(buf, 4, buf + 2, 0); }
static void null(void) { used(NULL); }
int main(void) {
  List l = {0};
  assert(add_name(&l, (const uint8_t *)"abc", 3) == 0 && used(&l) == 3 && !memcmp(l.data, "abc", 3));
  assert(add_name(&l, (const uint8_t *)"abc", 0) == -2);
  assert(smallest(4, 3, 9, -2) == -2);
  assert(total(buf, 3) == 6 && total(buf, 0) == 0 && empty_heap() == 0);
  assert(none(NULL, 5)); uint32_t w[2] = {0}; assert(!none(w, 2) && !none(w, 0) && !none((uint32_t *)((char *)w + 1), 0));
  assert(twice(21) == 42 && big(1ull << 40) && !big(3));
  assert(ticks() == 3 && tick() == 5);
  assert(stops(overlap) && stops(same) && stops(null) && !stops(apart) && !stops(empty));
  puts("ok");
}
