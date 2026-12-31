#!/bin/sh
set -eu
cbmc --bounds-check --pointer-check /calibration/cbmc.c
if cbmc -DBAD --bounds-check --pointer-check /calibration/cbmc.c > /tmp/cbmc-fail; then exit 1; fi
cat /tmp/cbmc-fail
grep -q 'VERIFICATION FAILED' /tmp/cbmc-fail
