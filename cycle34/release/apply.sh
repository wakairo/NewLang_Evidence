#!/bin/sh
# Post the notes of 0.7 and create the fixed release 0.7.1. Run it once, where `gh` is signed in.
set -eu
cd "$(dirname "$0")"
gh release create compiler-minus-0.7.1 -R wakairo/NewLang_Compiler \
  --target 5b1a13b0d576dbe0fb5e7d7ac7816371c889e1e4 \
  --title "Pank Minus 0.7.1" --notes-file compiler-minus-0.7.1.md --latest
gh release edit compiler-minus-0.7 -R wakairo/NewLang_Compiler --notes-file compiler-minus-0.7.md
