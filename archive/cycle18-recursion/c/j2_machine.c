#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum op { PUSH, ADD, MUL, SUB, DUP, JUMP, JUMP_ZERO, HALT };
struct instruction { enum op op; int value; };
bool run(const struct instruction *code, int size, int *result) {
    int stack[256], used = 0;
    for (int at = 0, steps = 0; at >= 0 && at < size && steps < 1000000; steps++) {
        struct instruction i = code[at++];
        int need = i.op == PUSH || i.op == JUMP ? 0 : i.op == ADD || i.op == MUL || i.op == SUB ? 2 : 1;
        if (used < need || used == 256) return false;
        switch (i.op) {
        case PUSH: stack[used++] = i.value; break;
        case ADD: used--; stack[used - 1] += stack[used]; break;
        case MUL: used--; stack[used - 1] *= stack[used]; break;
        case SUB: used--; stack[used - 1] -= stack[used]; break;
        case DUP: stack[used] = stack[used - 1]; used++; break;
        case JUMP: at = i.value; break;
        case JUMP_ZERO: if (stack[--used] == 0) at = i.value; break;
        case HALT: *result = stack[used - 1]; return true;
        }
    }
    return false;
}
