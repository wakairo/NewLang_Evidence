# 統合後のmain `35c23a28` での測り直し · 2026-12-24

- `sweep-suppressed-main.txt`：普通のmainと、旧経路を抑止したmain（`../tools/suppress.patch`）を、追跡中の `.nl` 2,407件で比べた結果。
- `unreached.txt`：抑止すると生成できない25件。`reasons.txt`：その25件を2通りに読んだときの診断（READING 1 が普通の経路）。
- `owner-choice-probe.patch`：残る11件のうち5件が、道筋ごとの検査（`choose_path`）で通るかを試した差分。**審査していない試作で、候補ではない。** 5件はGCC／Clang、O0／O2、ASanと確保失敗2通りで、確保と解放の順が旧経路の生成物と一致した。
