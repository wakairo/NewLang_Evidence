#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct parser { const char *at; bool failed; };
static double sum(struct parser *p);
static void spaces(struct parser *p) { while (*p->at == ' ') p->at++; }
static double factor(struct parser *p) {
    spaces(p);
    if (*p->at == '-') { p->at++; return -factor(p); }
    if (*p->at == '(') {
        p->at++;
        double v = sum(p);
        spaces(p);
        if (*p->at == ')') p->at++; else p->failed = true;
        return v;
    }
    char *end;
    double v = strtod(p->at, &end);
    if (end == p->at) p->failed = true;
    p->at = end;
    return v;
}
static double product(struct parser *p) {
    double v = factor(p);
    for (;;) {
        spaces(p);
        if (*p->at == '*') { p->at++; v *= factor(p); }
        else if (*p->at == '/') { p->at++; double d = factor(p); if (d == 0) { p->failed = true; return 0; } v /= d; }
        else return v;
    }
}
static double sum(struct parser *p) {
    double v = product(p);
    for (;;) {
        spaces(p);
        if (*p->at == '+') { p->at++; v += product(p); }
        else if (*p->at == '-') { p->at++; v -= product(p); }
        else return v;
    }
}
bool evaluate(const char *text, double *result) {
    struct parser p = { text, false };
    *result = sum(&p);
    spaces(&p);
    return !p.failed && *p.at == 0;
}
