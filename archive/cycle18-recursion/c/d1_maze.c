#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int shortest(const char *maze, int width, int height, int start, int goal) {
    int cells = width * height, head = 0, tail = 0, answer = -1;
    int *queue = malloc((size_t)cells * sizeof *queue), *distance = malloc((size_t)cells * sizeof *distance);
    if (queue && distance) {
        for (int i = 0; i < cells; i++) distance[i] = -1;
        distance[start] = 0; queue[tail++] = start;
        while (head < tail) {
            int at = queue[head++], x = at % width, y = at / width;
            if (at == goal) { answer = distance[at]; break; }
            static const int dx[] = { 1, -1, 0, 0 }, dy[] = { 0, 0, 1, -1 };
            for (int k = 0; k < 4; k++) {
                int nx = x + dx[k], ny = y + dy[k];
                if (nx < 0 || ny < 0 || nx >= width || ny >= height) continue;
                int next = ny * width + nx;
                if (maze[next] == '#' || distance[next] >= 0) continue;
                distance[next] = distance[at] + 1; queue[tail++] = next;
            }
        }
    }
    free(queue); free(distance);
    return answer;
}
