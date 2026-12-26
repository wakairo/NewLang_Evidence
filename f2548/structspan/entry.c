#include "tu.h"
bool close_token(tok_t *t, size_t n, size_t at, int32_t end) { if (at < n) { t[at].end = end; return true; } return false; }
