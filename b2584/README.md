# 証明の不足を一度に並べる試作（NewLang_Compiler #2584 のア、第18回の準備、Track B）

コンパイラは branch `claude/project-thread-5wjbzu` の `5ae06d51`。比べる相手は次の2つ。

- `544abfdc` までは main `9f7aa67a`。22,378本で合否、標準出力、最初の診断の違い0。
- `fb3d7ab` は、演算子の変更（#2560）だけの `9610cdd5`。演算子の変更は受理を広げるので、mainとは比べない。22,378本で違い0。`5ae06d51` は、この後に写しの直し方（`diagnose_syntax.c`）を減らしただけ。

| 道具 | 見る物 |
| --- | --- |
| `verdict.py BASE NEW` | 2つのcloneの `.nl` 全部と、`/tmp/w76/pub/*.jsonl`（Tの公開の集合）で、合否、標準出力、最初の診断が同じこと。`--errors=some` は、断った時に後ろへ足すだけであること |
| `drop.py NEW 原本...` | 通るプログラムから、要る確かめを2から6か所消し、1回で何か所出るか、余計な診断がいくつかを数える |
| `fuzz.py ASan版 本数` | 断られたプログラムをさらに壊して、落ちないこと |
| `miss.py NEW`、`idle.py NEW` | Vの公開の記録（`v2585/corpus-a.json`）で、先に出せなかった診断と、空振りの行を並べる |
| `forms.py BASE NEW 公開の集合...` | JSON形式（compiler `21d542b9`、比べる相手は `5c4acd41`）。合否、文、断った所が同じこと。直しを当てると、その場所を通ること。`EVERY=3` で3本に1本 |
| `fuzzjson.py ASan版 本数 公開の集合...` | 壊した入力で落ちず、全部の行がJSONとして読めること |

Tの公開の集合は `origin/track-t-memo` の `archive/**/*public.jsonl(.xz)` から取り出す。
