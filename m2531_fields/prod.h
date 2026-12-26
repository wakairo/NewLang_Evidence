#pragma once
#include <stdbool.h>
#include <stddef.h>
enum how { LOOK, COPY };
typedef struct state {
	struct { unsigned have; unsigned char *next; long long pos; } x;
	int fd; char mode; bool direct; double rate; unsigned long size; size_t len;
	enum how how; unsigned flag:1; unsigned width:5; int neg:3; bool bb:1;
	const int id; volatile int hits; unsigned char window[16]; int hist[4]; unsigned grid[2][3]; int *p;
	union { int i; unsigned u; } u;
} state;
