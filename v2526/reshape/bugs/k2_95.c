/* 95: K2。文字列でない値を NULL で返す代わりに、別の結果で返す。誤りの版と同じく、確かめずに使う */
#include <stdbool.h>
struct value { int type; const char *s; };
__attribute__((warn_unused_result)) static bool get_string(const struct value *v, const char **s) { if (v->type != 3) return false; *s = v->s; return true; }
unsigned hash(const char *s);
unsigned look(const struct value *v) { const char *s; get_string(v, &s); return hash(s); }
