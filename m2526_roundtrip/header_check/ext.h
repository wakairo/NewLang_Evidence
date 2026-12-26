#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#ifdef BIG
#define PAD char pad[24];
#else
#define PAD
#endif
struct conn { PAD int fd; unsigned long used; unsigned long long total; unsigned flag:1; char *buf; };
typedef struct db db;
db *db_open(const char *path, int mode);
int db_put(db *d, const void *p, size_t n);
void db_close(db *d);
long legacy(char *s, unsigned n);
