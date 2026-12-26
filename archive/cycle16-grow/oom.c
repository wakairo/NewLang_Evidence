/* every allocation in turn fails; the program must free the rest (LeakSanitizer says so at the end) */
#include <stddef.h>
#include <stdlib.h>
long fail_at = -1, count_;
void *__real_malloc(size_t); void *__real_calloc(size_t, size_t);
void *__wrap_malloc(size_t n) { return count_++ == fail_at ? NULL : __real_malloc(n); }
void *__wrap_calloc(size_t a, size_t b) { return count_++ == fail_at ? NULL : __real_calloc(a, b); }
