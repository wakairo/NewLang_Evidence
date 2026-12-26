#ifndef H_H
#define H_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>
#include <sys/wait.h>
extern int h_fail_at, h_allocs, h_frees, h_on, h_bad, h_checks;
extern volatile int *h_shared;
void h_begin(void);
void h_init(void);
int h_done(void);
void h_mark(void);
/* T: value. C: successful allocations and releases of the call just made. F: the k-th allocation of the next call fails. */
#define T(e, want) do { h_begin(); __typeof__(e) h_v = (e); h_on = 0; h_fail_at = 0; __typeof__(e) h_w = (__typeof__(e))(want); h_checks++; \
  if (h_v != h_w) { h_bad++; printf("VALUE line %d: %s got %lld want %lld\n", __LINE__, #e, (long long)h_v, (long long)h_w); } } while (0)
#define C(a, f) do { h_checks++; if (h_allocs != (a) || h_frees != (f)) { h_bad++; printf("COUNT line %d: alloc %d free %d want %d %d\n", __LINE__, h_allocs, h_frees, (a), (f)); } } while (0)
#define F(k) (h_fail_at = (k))
#define S(e, want) do { h_checks++; if (strcmp((e), (want)) != 0) { h_bad++; printf("TEXT line %d: %s got %s\n", __LINE__, #e, (e)); } } while (0)
/* TRAP: the call must not return, and the C function must not begin. */
#define TRAP(e) do { h_checks++; fflush(stdout); h_init(); h_shared[0] = 0; pid_t h_p = fork(); if (h_p == 0) { (void)(e); _exit(0); } \
  int h_s = 0; waitpid(h_p, &h_s, 0); \
  if (WIFEXITED(h_s) && WEXITSTATUS(h_s) == 0) { h_bad++; printf("TRAP line %d: %s returned\n", __LINE__, #e); } \
  if (h_shared[0]) { h_bad++; printf("TRAP line %d: the C function began\n", __LINE__); } } while (0)
#endif
