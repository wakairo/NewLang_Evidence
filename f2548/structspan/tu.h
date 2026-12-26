#include <stdint.h>
#include <stddef.h>
#include <stdbool.h>
typedef struct { uint32_t type; int32_t start, end, size;
#ifdef LINKS
 int32_t parent;
#endif
} tok_t;
#ifdef GUARD   /* 生成するヘッダに置く照合 */
_Static_assert(sizeof(tok_t) == GUARD, "tok_t: layout differs from the generated unit");
#endif
bool close_token(tok_t *tokens, size_t tokens_len, size_t at, int32_t end);
