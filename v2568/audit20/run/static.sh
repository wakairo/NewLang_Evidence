#!/bin/bash
cd $1; F="-std=gnu17 -O2 -Wall -Wextra"
echo "# gcc -Wall -Wextra -fanalyzer"; gcc-14 $F -fanalyzer -c shelf.c -o /dev/null
echo "# clang --analyze"; clang --analyze -std=gnu17 -Xclang -analyzer-output=text -o /dev/null shelf.c
echo "# clang-tidy"; clang-tidy -quiet -checks='-*,bugprone-*,-bugprone-easily-swappable-parameters,cert-*,clang-analyzer-*,-clang-analyzer-security.insecureAPI.DeprecatedOrUnsafeBufferHandling' shelf.c -- -std=gnu17 2>/dev/null
echo "# end"
