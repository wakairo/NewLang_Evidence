# 価値の予備検証の索引（2026-12-25 JST、サイクル第11回と並行）

結果のまとめと次の判断は NewLang_Compiler のissue「価値の予備検証の入口」にある。ここは、原本のcommitが消えないようにするための索引である。

| 記録 | 固定したcommit |
| --- | --- |
| AIの読解の最初の予備と、上端探し | [69ef47d0](https://github.com/wakairo/NewLang_Evidence/tree/69ef47d0b636bcd5d6da37b813817abddecd2d6a/v2496/reading/results) |
| 普通のバグの読解（格子、メモリ21題材）と、書けるかの調べ | f7417b58d7a9120a56a2f0901e34c916a658f974 の `ordinary-bugs/` |
| 核心だけの差し替え | [e4dc1dd9](https://github.com/wakairo/NewLang_Evidence/tree/e4dc1dd99d02209676286234707f0e51760f375c/core-swap) |

- 上の3つは、このcommitの祖先にしてある。このcommitが残る限り、3つとも残る。最初の2つは中身をここへ写していない（`git merge -s ours`）ので、上のcommitを開いて読む。
- `ordinary-bugs/` には、本番用の題材の控えも入っている。**言語の開発に関わる人は、結果のファイル以外を開かない。** 本番を始めるまで、だれも本番用の題材を選別も分類もしない。
