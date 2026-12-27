#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct setting { char section[32], name[32], value[96]; };
static char *trim(char *s) {
    while (isspace((unsigned char)*s)) s++;
    char *end = s + strlen(s);
    while (end > s && isspace((unsigned char)end[-1])) end--;
    *end = 0;
    return s;
}
int read_ini(FILE *in, struct setting *list, int max) {
    char line[256], section[32] = ""; int count = 0;
    while (fgets(line, sizeof line, in)) {
        char *s = trim(line);
        if (*s == 0 || *s == ';' || *s == '#') continue;
        if (*s == '[') { char *end = strchr(s, ']'); if (!end) return -1; *end = 0; snprintf(section, sizeof section, "%s", s + 1); continue; }
        char *equal = strchr(s, '=');
        if (!equal || count == max) return -1;
        *equal = 0;
        snprintf(list[count].section, sizeof list->section, "%s", section);
        snprintf(list[count].name, sizeof list->name, "%s", trim(s));
        snprintf(list[count].value, sizeof list->value, "%s", trim(equal + 1));
        count++;
    }
    return count;
}
const char *find_setting(const struct setting *list, int count, const char *section, const char *name) {
    for (int i = 0; i < count; i++) if (!strcmp(list[i].section, section) && !strcmp(list[i].name, name)) return list[i].value;
    return NULL;
}
