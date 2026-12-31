# 第32回 Pの関数正常出口の対照

#2660の固定候補 `b51abef678038a5425225b9af8ea62fb36c1c83d` に、前段の観測差分と今回の差分をこの順に適用した。今回の研究枝は `67ad214cd582683faa8f15bcecbb3266c9b7b632`、tree `8288bd209c344527c00e37f8a9aefed27e6bd4e7`。#2660のHEADはこの観測では更新していない。 [前段の差分](../callee-exit-observation/callee-exit-observer.patch) · [今回の差分](paired-post-observer.patch)

呼び出し位置、callee本体、正本IF両腕、各腕の元の結果と関数退出後の状態を一組にして照合した。共通の値IDは発行しない。各腕を通常の関数退出まで検査し、所有結果では実root・Allocation・Domainと反対腕の責務終了を検査した。Vacantでは実際の空タグを確認し、その腕に所有rootを要求しない。反対側が所有結果を返す場合は、Vacant側でその元の終了も確認する。

| 入力 | CHECKで証拠を照合 | C17の検査工程で証拠を照合 | 通常CHECK / C17 |
| --- | ---: | ---: | --- |
| 公開s5原本 | 4/4 | 4/6 | 0 / 3 P13 |
| s5の片引数をVacantに固定 | 4/4 | 4/5 | 0 / 0 |
| s5の両引数をVacantに固定 | 4/4 | 4/5 | 0 / 0 |

表の分母は、一つの入力で検査器が当該実callを評価した回数。両腕の退出と元の照合まで成功し、証拠の照合に入った回数を数えた。24件が証拠照合を通り、同じ観測から作った3種類の不整合（call IDの無効値、別腕の代用、別腕の退出状態の代用）は計72件が拒否された。拒否された4観測は全て `formal-binding`。C17側だけに現れ、各腕の実元、反対側の終了、射影した継続frameの比較は成立している。

## 4観測の原因

`walk_body` は実際にformalを束縛した作業worldと、成果物が保持するworldを別々に持てる。4観測すべてで両worldが別で、保持側の束縛が2件だった。作業側ではformalの手前までの束縛が6、22、22、14件あり、その直後の型と非Copy結果IDが元actualと3/3一致した。したがって、この4件では、保持worldからの束縛の読み出しが照合に足りない。新しいactual・formalの対応又は異なる継続状態は観測しなかった。 [s5のC17原ログ](s5_loop_helper_choice.c17.log) · [片側VacantのC17原ログ](s5-one-vacant.c17.log) · [両側VacantのC17原ログ](s5-both-vacant.c17.log)

## 残件

正常出口の証拠を発行する際、formal束縛時に確定した順序付きactual・formalの対応をHの私有台帳に保持し、正本callee、実callsite、二つの生存する退出証拠へ結ぶ。現状は寿命付きの正式な発行機構がなく、同じ関数内で捕捉した状態を観測できた範囲にとどまる。後続のterminalを各退出world上で通常検査し、消費後だけ共通状態に合流する実装と、CHECKとC17双方で同一のcallee本体を扱う実装が必要。C17でcalleeとcallerのterminalは各一回実行する。d4の定義検査にはmodel worldのformalの位置で由来を証拠化し、実call時にactualへ結びつける処理も残る。 [前段のd4観測](../callee-exit-observation/README.md) · [Mの設計レビュー](https://github.com/wakairo/NewLang_Evidence/blob/26329a7cf798796f1bde2c7a79e1932edfc4860a/cycle32_m/SUMMARY.md#2660の実装レビュー選択するヘルパーと端末を別の関数で呼ぶ場合)

## 再現

GCC 14.2のRelease frontendを固定候補と2差分適用後の両方でビルドする。公開s5原本と、このディレクトリの2対照に各frontendを適用する。 `NEWLANG_P2657_EXIT_OBSERVE=ch newlangc --check 入力.nl` と `NEWLANG_P2657_EXIT_OBSERVE=ch newlangc --emit-c17-to 出力.c 入力.nl`。後者は既存C出力のある状態から実行し、s5ではP13の前後で元の出力を保全することを確認した。対照2本は生成Cが基線とバイト一致し、厳格C17（`gcc -std=c17 -Wall -Wextra -Werror -pedantic`）とUBSan（`gcc -std=c17 -fsanitize=undefined -fno-sanitize-recover=all`）の実行がそれぞれ終了0だった。 [公開s5原本](https://github.com/wakairo/NewLang_Evidence/blob/acbe556e92a86a170172242c49b6c2cc7a7bcfcc/advisor-probes/compiler-e3295614/choice-called-from-loop/own/s5_loop_helper_choice.nl) · [終了コード](entry-status.tsv) · [実行結果](native-and-output.txt) · [ハッシュ](sha256sums.txt)
