# C review of #2407 V1 and #2406 V1

#2407 head 3a4858c14c99f0a976f69c36e90cb3a2a3480741, tree 14f2dd2b906f16613b3c766aa733c52f0e649e5a.
#2406 head 1fcd25f70bb0ad9c473d7fafb78bc48e3f49ef4a, tree ea21094055c68b2463a4c24d72686f6d7464ad9d.
Both have sole parent f3976f1e7a819fc07d6cb24a9126f1f01847b093.
Sparse production builds used GCC 14.2, -std=c17 -O0 -Wall -Wextra -Wpedantic -Werror -Iinclude src/*.c.
The read-only checked observer links the same sources excluding src/main.c and uses the existing tests/support node loader against nested-return.nl.
positive-results.txt and exit-projection.txt record identical reruns of the verified inputs and binaries. The first local preparation errors (an omitted binding and a wrong CLI flag) were saved separately. The first #2406 harness command passed an empty sanitizer option and stopped at GCC with a missing -fsanitize argument. The UBSan rerun uses gcc undefined. During archiving we returned the source checkout to #2406 before invoking its public harness.
