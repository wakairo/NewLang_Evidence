/* 133: K2。特別な数の代わりに種類で返す。戻り：種類を取り違える */
enum got { VALID, PARTIAL, INVALID };
enum got validate(const char *s, long n, unsigned *c);
int is_char(const char *s, long n) { unsigned c; return validate(s, n, &c) != INVALID; }
