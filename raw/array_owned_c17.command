LC_ALL=C gcc -std=c17 -pedantic-errors -Wall -Wextra -Werror -O2 -I"$pinned_repo/include" array_owned.c -Wl,--start-group "$trial_build"/libnewlang*.a -Wl,--end-group -o raw/array-owned
