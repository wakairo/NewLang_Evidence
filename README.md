# 第32回 独立 Track F #2661 通常の明示Return

**指定範囲で採用可。** 旧formal二つの責務を終え、通常列の最後で登録済みの実producer呼出しの全結果を一度返すe7を確認した。候補は `153e374e3817baf7fd973155c5ed95f81e603bf3`、tree `0bee9c65e8e351f95386f3d0c9a66a3dceb85c17`。親は #2659 の `433eedfc28f57312f1c04fab7fe5f99aa011eb0f`、tree `549a852f09fcd6c4023b6f6477e75f0c3042746f`。 [C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2657#issuecomment-8249182089) · [M裁定](https://github.com/wakairo/NewLang_Evidence/blob/547272562a0350d981a5a726056b8aeeb7f57efd/cycle32_m/VERDICT.md)

- 実装側と別のF Cloudで二版を GCC 14.2.0、CMake 3.31.10、Release frontend-onlyでビルド。固定両版のCURRENT_SPEC、Pank Minus 0.7、errataのハッシュが一致した。§§18.1d、18.3、18.5、18.8、27.9、34.8に従い、通常Returnの全体移転、旧formalの退出責務、scope依存の非逃避を照合した。唯一の正本Return・post-state・値番号・型を通常列末尾のReturnノードとつなぎ、そのinitializerのみから同じ登録済みBODYの実結果を確認する。非到達Returnは発行の根拠にならず、loopのReturnに新しいproducer判定を渡さない。旧formalそれぞれの終端と、新root・世代・governing Domain・元Allocationの全範囲と生存の検査は既存処理を経る。 [候補差分](https://github.com/wakairo/NewLang_Compiler/pull/2661/files)
- Fの固定15入力は元の `producer-explicit-return.nl` の1本だけ改善した。CHECK／Cライブラリ生成とも基点rc 3 `CUSTODY-RETURN-ORIGIN` から候補rc 0。ライブラリと、通常C17生成を通る独立の実行ファイル版を、入力1・7と確保3回の8成否組合せで各16/16確認。GCCとClang 19.1.7の厳格C17、GCC ASan+UBSanの各構成で実行した。旧成功分は試行順に解放してから新しい確保を一度試み、成功なら結果7と解放、失敗なら結果0を得る。実行ファイル版はmaskが選ぶ期待値をPank側でもassertした。tailのdirect／bound／reboundも各16/16。 [先行Fの原本](https://github.com/wakairo/NewLang_Evidence/tree/a73a85171ac9dd129ae2497482441fd9887a3741/inputs)
- 元のlive formalと§18.1eの腕内別元e3に加え、明示Return派生6本も両入口で先頭診断が一致した。live formalは `P5-SCOPE-OBLIGATION`。腕、複数退出、ループの派生の先頭診断は `P13-JOIN-PRECISION` または `P14-LOOP-PRECISION`。ローカルブロック内Returnと束縛済みの値を返す形は `CUSTODY-RETURN-ORIGIN` のまま。全拒否で記名の既存出力の内容・inode・mtimeを保ち、未作成の出力は生成しなかった。
- 公開固定114本はCHECK受理92、指定C17／Cライブラリ生成受理76、C生成拒否38。両版で判定、診断、出力保全が一致した。成功時のC/H 85ファイルのうち67はバイト一致、18はライブラリ先頭のコンパイラ識別用ハッシュだけが異なった。 [公開固定原本と一覧](https://github.com/wakairo/NewLang_Evidence/tree/a73a85171ac9dd129ae2497482441fd9887a3741/public)
- #2660との組合せ、異なる腕やループからownerを関数外へ返す一般化、束縛を挟む明示Returnの修復、main向け必須CIはこの採用判定の範囲外。負例のwrong-domainはscope診断が先行するため、独立したDomain目的診断は未到達。公開114本のnative全件は未実行。

## 復元

GCC 14.2、CMake 3.31、Python 3、GNU ld、Clang 19.1.7を用いる。必要に応じてCMAKEとCLANGを指定する。Clangをローカルに展開する場合はDebian trixieのclang-19、libclang-cpp19、libclang-common-19-dev、libclang-rt-19-devの同版で揃え、usr/lib/x86_64-linux-gnuをLD_LIBRARY_PATHに加える。

~~~sh
git init f32-2661-evidence
git -C f32-2661-evidence remote add origin https://github.com/wakairo/NewLang_Evidence.git
git -C f32-2661-evidence fetch --no-tags --depth=1 origin refs/heads/archive/f2657-cycle32-2661
git -C f32-2661-evidence checkout --detach FETCH_HEAD
cd f32-2661-evidence
sha256sum -c MANIFEST.sha256
gzip -t results/raw-logs.tar.gz
bash tools/build.sh /tmp/f32-2661-build
bash tools/replay.sh /tmp/f32-2661-build /tmp/f32-2661-replay
python3 -B tools/compare-public.py /tmp/f32-2661-replay > /tmp/f32-2661-public-output.tsv
cmp results/public-output.tsv /tmp/f32-2661-public-output.tsv
~~~

`results` にバージョン、SHAとtree、ビルドログ、両入口集計、生成物の照合、stdout／stderrと生成C/Hの圧縮原本を置いた。公開入力は先行Fの固定commitからGitで取得し、全入力のSHA-256を `INPUTS.sha256` に記録した。原本比較に使うC17正例の派生は、コンパイラのassertの制限に合わせて呼出し結果を一度束縛した。 [Fの前回報告](https://github.com/wakairo/NewLang_Compiler/issues/2657#issuecomment-8248982418)
