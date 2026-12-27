# 証明の不足を一度に並べる試作（NewLang_Compiler #2584 のア、第18回の準備、Track B）

コンパイラは branch `claude/project-thread-5wjbzu` の `544abfdc`、比べる相手は main `9f7aa67a`。

| 道具 | 見る物 |
| --- | --- |
| `verdict.py BASE NEW` | 2つのcloneの `.nl` 全部と、`/tmp/w76/pub/*.jsonl`（Tの公開の集合）で、合否、標準出力、最初の診断が同じこと。`--errors=some` は、断った時に後ろへ足すだけであること |
| `drop.py NEW 原本...` | 通るプログラムから、要る確かめを2から6か所消し、1回で何か所出るか、余計な診断がいくつかを数える |
| `fuzz.py ASan版 本数` | 断られたプログラムをさらに壊して、落ちないこと |
| `miss.py NEW`、`idle.py NEW` | Vの公開の記録（`v2585/corpus-a.json`）で、先に出せなかった診断と、空振りの行を並べる |

Tの公開の集合は `origin/track-t-memo` の `archive/**/*public.jsonl(.xz)` から取り出す。
