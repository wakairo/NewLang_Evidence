#!/bin/sh
# Put the warning of #2713 on the release 0.7.1. Run it once, where `gh` is signed in.
set -eu
cd "$(dirname "$0")"
gh release edit compiler-minus-0.7.1 -R wakairo/NewLang_Compiler --notes-file compiler-minus-0.7.1.md
