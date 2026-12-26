/* 109: K2。parse_offset の結果に「捨てたら警告」を付けた。誤りの版の呼び方のまま */
#include <stdbool.h>
#include <stdint.h>
__attribute__((warn_unused_result)) bool parse_offset(char **pos, int32_t *target);
int32_t dlt(char **pos, int32_t std) { int32_t dlt = 0; parse_offset(pos, &dlt); if (dlt == 0) dlt = std - 3600; return dlt; }
