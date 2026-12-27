#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int top(const int *a, int n, int k, int *heap) {
    int used = 0;
    for (int i = 0; i < n; i++) {
        int at;
        if (used < k) {
            at = used++;
            while (at > 0 && heap[(at - 1) / 2] > a[i]) { heap[at] = heap[(at - 1) / 2]; at = (at - 1) / 2; }
            heap[at] = a[i];
        } else if (k > 0 && a[i] > heap[0]) {
            at = 0;
            for (;;) {
                int child = 2 * at + 1;
                if (child >= used) break;
                if (child + 1 < used && heap[child + 1] < heap[child]) child++;
                if (heap[child] >= a[i]) break;
                heap[at] = heap[child]; at = child;
            }
            heap[at] = a[i];
        }
    }
    return used;
}
