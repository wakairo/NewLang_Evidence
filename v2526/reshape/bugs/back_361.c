/* 361: K8。呼ぶ側のバッファに書く。戻り：同じバッファを2回使う */
#include <string.h>
char *resolve(char *to, size_t n, const char *name);
int current(const char *a, const char *b) { char buf[64]; char *x = resolve(buf, sizeof buf, a); char *y = resolve(buf, sizeof buf, b); return strcmp(x, y) == 0; }
