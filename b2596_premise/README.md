# 前提を1度だけ示し、呼ぶ所で照合できるか（#2596、Track B、2026-12-28）

main `64ecc574` の `--check` だけを使う。コンパイラは変えていない。設計の比較は #2596 のTrack Bのコメント。

- `shelf.py`：Vの「棚の札」で、関数が入口で `assert` する前提を、呼ぶ所の事実だけで示せるかを1つずつ聞く。`shelf.txt` は結果。題材は `claude/project-thread-k5upkk` の `v2568/same/run/pank/0-shelf.nl` から `//@` の行を除いた物。
- `twelve.py`：公開の試験Aの12か所（`v2585/TWELVE.md`）で、呼ぶ側もPankなら前提を示せるかを聞く。ページの詰め直しの呼ぶ側はTrack Bの下書きで、作者のコードではない。`twelve.txt` は結果。

```
git show e36ea5e4a:v2568/same/run/pank/0-shelf.nl | grep -v '^ *//@' > /tmp/shelf.nl
python3 shelf.py NEWLANGC /tmp /tmp/shelf.nl
python3 twelve.py NEWLANGC /tmp
```
