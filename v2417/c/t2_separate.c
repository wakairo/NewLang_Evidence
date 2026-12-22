/* 上流の本文が見えない通常の使い方。宣言だけを <search.h> から得る。 */
#define _DEFAULT_SOURCE
#define _XOPEN_SOURCE 700
#include <search.h>
#include <stddef.h>
typedef struct item { struct item *next, *prev; unsigned char payload; } Item;
#define NODE Item
#define INSERT insque
#define REMOVE remque
#include "t2_life.h"
