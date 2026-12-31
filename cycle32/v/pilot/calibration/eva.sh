#!/bin/sh
set -eu
frama-c -eva /calibration/eva-good.c > /tmp/eva-good
cat /tmp/eva-good
if grep -Eq 'out of bounds|out of bound|invalid memory|uninitialized' /tmp/eva-good; then exit 1; fi
frama-c -eva /calibration/eva.c > /tmp/eva-bad
cat /tmp/eva-bad
grep -Eq 'out of bounds|out of bound|invalid memory|uninitialized' /tmp/eva-bad
