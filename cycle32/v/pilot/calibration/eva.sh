#!/bin/sh
set -eu
frama-c -eva /calibration/eva.c > /tmp/eva
cat /tmp/eva
grep -Eq 'out of bounds|out of bound|invalid memory|uninitialized' /tmp/eva
