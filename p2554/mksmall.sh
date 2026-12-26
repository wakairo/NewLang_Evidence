. /tmp/env.sh; cd /home/user/p2476; cp src/*.[ch] /tmp/m/ts/src/; cd /tmp/m/ts
sed -i "s/MAX_COMBINED_FACTS = 8/MAX_COMBINED_FACTS = ${1:-3}/;s/MAX_COMBINATIONS = 20000/MAX_COMBINATIONS = ${2:-300}/;s/SHORT_COMBINATIONS = 256/SHORT_COMBINATIONS = 100/;s/EXAMPLE_ROUNDS = 64/EXAMPLE_ROUNDS = ${3:-3}/;s/EXAMPLE_VALUES = 256/EXAMPLE_VALUES = ${4:-256}/" src/linear_facts.c
sed -i "s/NL_LINEAR_TERMS = 8/NL_LINEAR_TERMS = ${5:-4}/" src/linear_facts.h
ninja -C /tmp/m/cs newlangc 2>&1 | grep -E "error|FAILED|Linking"
