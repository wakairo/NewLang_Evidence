#!/bin/sh
# Create the fixed release 0.7.2 and warn on 0.7.1 and 0.7. Run it once, where `gh` is signed in.
set -eu
cd "$(dirname "$0")"
R=wakairo/NewLang_Compiler
gh release create compiler-minus-0.7.2 -R "$R" \
  --target ddb91f13e3eb73a507c6184c17af4f51e3277359 \
  --title "Pank Minus 0.7.2" --notes-file compiler-minus-0.7.2.md --latest
gh release edit compiler-minus-0.7.1 -R "$R" --notes-file compiler-minus-0.7.1.md
gh release edit compiler-minus-0.7 -R "$R" --notes-file compiler-minus-0.7.md
