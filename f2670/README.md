# #2670 がいつ入ったか（Track F、第34回）

`at.sh SHA` は版を組み立てて5つの例の終了コードを出す。`bis.py 例 新しいSHA 古いSHA` は、最初に受理した版を二分で探す（`/tmp/b/all` に `git log --first-parent --format=%h origin/main` を置く）。`ctl.nl` は正しい対照。
