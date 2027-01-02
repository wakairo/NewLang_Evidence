#!/bin/sh
# Create the fixed release 0.7.2 and warn on 0.7.1 and 0.7. Run it once, where `gh` is signed in.
set -eu
cd "$(dirname "$0")"
R=wakairo/NewLang_Compiler
gh release create compiler-minus-0.7.2 -R "$R" \
  --target daaf84154eab11cf0d1f1ac926fc4187e0cd3263 \
  --title "Pank Minus 0.7.2" --notes-file compiler-minus-0.7.2.md --latest
gh release edit compiler-minus-0.7.1 -R "$R" --notes-file compiler-minus-0.7.1.md
gh release edit compiler-minus-0.7 -R "$R" --notes-file compiler-minus-0.7.md
