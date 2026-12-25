#include "harness.h"
#include ENTRY_HEADER
int main(void) {
    const char cut[6] = {'a', ',', '\0', ',', ',', '\0'};
    const char high[3] = {'x', (char)0xe9, '\0'};
    EQ(comma_count(NULL), 0); EQ(comma_count(""), 0); EQ(comma_count("a,b,,c"), 3); EQ(comma_count(","), 1);
    EQ(comma_count("plain"), 0); EQ(comma_count(cut), 1);
    EQ(name_length(""), 0); EQ(name_length("Pank"), 4); EQ(name_length(cut), 2);
    EQ(last_char(""), 0); EQ(last_char("Pank"), 'k'); EQ(last_char(high), 0xe9);
    FINISH();
}
