#include <config.h>
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include "c163.h"
bool byte_class(const bool *isprint, const bool *isspace, uint32_t wide_char, bool single_byte, bool *prints, bool *in_word)
{ if (single_byte && wide_char <= 255) { *prints = isprint[wide_char]; *in_word = !isspace[wide_char]; return true; } return false; }
