/* 第19回 R：C の試験プログラムの共通部分。PANK_HEADER は、測る時に生成されたヘッダを指す。 */
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include PANK_HEADER

static int failures;
#define CHECK(condition) do { if (!(condition)) { ++failures; fprintf(stderr, "MISMATCH %s:%d %s\n", __FILE__, __LINE__, #condition); } } while (0)
#define FINISH() do { if (failures == 0) puts("VALUES OK"); return failures != 0; } while (0)
