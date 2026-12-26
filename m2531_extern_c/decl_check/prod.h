#include <stddef.h>
#include <stdbool.h>
typedef struct List List;
int  put_int(List *l, const char *s, size_t n);
int  put_uint(List *l, const char *s, unsigned n);
int  put_wide(List *l, unsigned long long v);
int  put_void(List *l, const void *s, size_t n);
int  put_i32s(List *l, const int *s, size_t n);
long ret_long(const List *l);
int  ret_int(const List *l);
void ret_void(const List *l);
const char *ret_ptr(const List *l);
int  nonconst(List *l);
void list_free(List *l);
int  oldstyle();
int  logf_(const char *fmt, ...);
enum mode { A, B }; int take_enum(enum mode m);
#define m_count(l) (ret_int(l) + 1)
