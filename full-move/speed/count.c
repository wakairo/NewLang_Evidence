#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define JSMN_HEADER
#include "orig.h"
static char s[1 << 22];
static size_t n;
static void put(const char *x) { size_t k = strlen(x); memcpy(s + n, x, k); n += k; }
static void space(void) { put((const char *[]){"", "", " ", "\n\t", "\r\n"}[rand() % 5]); }
static void string(void) { put((const char *[]){"\"\"", "\"a\"", "\"key 1\"", "\"a\\n\\\"b\\/\"", "\"\\u00e9x\"", "\"{[,:]}\"", "\"\xc3\xa9\""}[rand() % 7]); }
static void value(int deep)
{
	int k = rand() % (deep ? 6 : 4), m = rand() % 5;
	space();
	if (k < 2) string();
	else if (k < 4) put((const char *[]){"0", "-12.5e3", "true", "false", "null", "1234567"}[rand() % 6]);
	else {
		put(k == 4 ? "{" : "[");
		for (int i = 0; i < m; i++) {
			if (i) put(",");
			if (k == 4) { space(); string(); space(); put(":"); }
			value(deep - 1);
		}
		space();
		put(k == 4 ? "}" : "]");
	}
	space();
}
#define TOK (1 << 20)
static jsmntok_t a[4000];
int main(int c,char**v){srand(7);n=0;put("[");while(n<4000){if(n>1)put(",");value(5);}put("]");s[n]=0;jsmn_parser p;for(int i=0;i<200;i++){jsmn_init(&p);if(jsmn_parse(&p,s,n,a,4000)<=0)abort();}printf("%u tokens %zu\n",p.toknext,n);}
