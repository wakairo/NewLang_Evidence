# 第31回 #2656 独立Track F

**#2653・#2654の指定範囲は採用可。#2655は版内C17未達を維持。** 固定HEAD `4375d52ab04bcd88f852394fa8805aa05f64c6b1`／tree `4714ca3b5564bbac2d34ec1eaa50e566d021f841`。実base `9f28497f0b37a52d7af1ddf74085bb57521ac3e1`／tree `f2c2673a3668f1a3439213428634b4323179c8fb`。指定仮合成 `b9028c7f5df96c13418441f3426b62c6907328f9` とPRが表示した仮合成 `43207cb097b6566903beed1ce83a61e562c04bd3` は同じ親・同tree。比較の正本blobとerrataは一致。別F Cloudで固定版を取得し、GCC 14.2・CMake 3.31.10 Release frontend-onlyでビルドした。 [C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8242969420) · [固定版](results/identity)

## #2653の直接フィールドとCopy条件

選択した実Parcelを返す `selected-owner-field` と直接flagの対照は、基線の両入口 `SPAN-ELEMENT-BOUNDS` から候補の両入口0へ移った。既知の真・偽で長さ13/4の実元に添字12/3をそれぞれ適用し、選ばない領域を先に、選んだ領域を後で一度解放。実長を守る対照も維持した。未知のCopy Boolを実確保の成否で作るF対照は、候補で実元のscore 1/2と両側の解放順を照合。基線拒否の事前予測に対し、基線でも両入口0と同じ6経路のnative結果を観測した。別条件と長さ13/4ちょうどの添字は両入口 `SPAN-ELEMENT-BOUNDS`、到達しない側のbool添字は `SPAN-INDEX-TYPE`。出力を保全した。ソースでは値の由来を問合せ元の関数に留め、選択したフィールドの供給辺と長さを対応させる。 [F測定](results/matrix-head.tsv) · [#2653](https://github.com/wakairo/NewLang_Compiler/issues/2653)

## #2654の短絡と公開条件

`p && probe()` の左真と `p || probe()` の左偽は基線の `P13-JOIN-PRECISION` から候補の両入口0。左だけで決まる反対2条件では一時確保0回。右到達時は一度だけ2要素を試行し、成功で一時領域を先に解放し、次に相手・選択した実元の順で終了した。失敗時は一時領域の解放がなく、選択に応じて旧元の解放順が逆になった。複数失敗を含め、各実ownerの有無と一回の解放をトレーサで照合。相手の元を閉じ忘れる例は両入口 `P6-AVAILABILITY-JOIN`、出力を保全した。 [対照と期待](inputs/plan.json) · [#2654](https://github.com/wakairo/NewLang_Compiler/issues/2654)

通常の引数なしmainに限定して、CHECKは両経路の認証済みグラフを保持する。C17はworldごとに出力を一時領域へ作り、バイト数と内容が一致した時だけ通常出力を行う。読取り用ビルドで右到達のAND/ORの2案はそれぞれバイト一致し、無変更版の公開Cも同一。 #2655 のM・Pの公開原本は双方CHECK 0、C17 4／`owner continuations need different C17 plans`。既存ファイルの内容・inode・更新時刻と未作成先を保全した。両案の差は後続 `close_letter` のVacant腕の有無にも及ぶ。腕内で終了するM対照は両入口0、8経路で期待順と一致。 [観測表](results/plans.tsv) · [#2655](https://github.com/wakairo/NewLang_Compiler/issues/2655)

Cライブラリと実験u8では所有例にパス比較が適用されず、公開は両版で `P13-JOIN-PRECISION`。Cライブラリの `.c`・`.h` は既存・未作成の双方を保全し、実験用入口では拒否後の標準出力0バイト。通常Copy例は両版で受理し、生成Cを実C呼出し側とリンクしてライブラリの37、実験用関数の23を確認した。 [入口測定](results/matrix-head.tsv)

## 既存下限と未測定範囲

固定20対照は候補の11公開・9拒否で全期待と一致。厳格GCC、Clang、ASan＋UBSanの実行は各57/57。前回公開104本の終了・先頭診断・出力保全・通常native表を維持し、版内74/74。通常CLIは共通3054本で同一、候補に増えた1本を受理し3055/3055。関連GCC CTest 4/4、厳格Clang holdingはASanあり・なしで成功。別にClang ASanでビルドしたコンパイラで重点6入力の両入口を実行し、期待12/12でアドレス・リーク診断なし。全CTest、LLVM、非公開R試料はFの実測範囲外。版の完成保証は#2655の未達を含めて扱う。 [公開表](results/public.tsv) · [ASanコンパイラ測定](results/checker-asan.tsv) · [原ログ](results/raw-logs.tar.gz) · [復元](REPLAY.md)
