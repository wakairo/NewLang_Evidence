#!/bin/sh
set -eu
p=${1:-/calibration}
cd "$(mktemp -d)"
newlangc --check "$p/probe.nl"
if newlangc --check "$p/probe-invalid.nl" >reject.log 2>&1; then
    cat reject.log
    exit 1
fi
cat reject.log
newlangc --contracts=check --emit-c-library emitted "$p/probe.nl" --c-header "$p/probe.h"
for s in "$p/probe.c" emitted.c; do
    extras=
    if [ "$s" = emitted.c ] && [ -f emitted_extern.c ]; then extras=emitted_extern.c; fi
    for settings in '-O2' '-O1 -g -no-pie -fsanitize=address,undefined'; do
        gcc-14 -std=c17 -Wall -Werror -Wno-unused-function -Wno-unused-variable \
            -Wno-unused-parameter -Wno-unused-but-set-variable $settings \
            "$s" $extras "$p/probe-host.c" -Wl,--wrap=malloc,--wrap=calloc,--wrap=free -o app
        ASAN_OPTIONS=detect_leaks=1 UBSAN_OPTIONS=halt_on_error=1 ./app
    done
done
