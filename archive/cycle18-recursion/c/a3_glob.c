#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

bool match(const char *pattern, const char *name) {
    if (*pattern == 0) return *name == 0;
    if (*pattern == '*') return match(pattern + 1, name) || (*name && match(pattern, name + 1));
    if (*name == 0) return false;
    return (*pattern == '?' || *pattern == *name) && match(pattern + 1, name + 1);
}
