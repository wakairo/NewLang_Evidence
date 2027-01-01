# 第32回 独立Track F #2661 新HEADの再審査

**通常列の末尾で実producerの呼出し結果を直接返す明示Returnに限り、採用可。** 審査したHEADは `ab00de0b032039528d1f328e5fe7a4d7cab9d055`、tree `1573e71bc32818179faaa1e5fb592e97a06e9938`。仮合成 `d36dc3e8df409de69887ae85be9e82dca1ad9472` も同じtree。新基点は #2660 採用後のmain `e1cfa1601f5236eb8a11ca0c98b0ef37f94c6fff`、tree `33abc30c753c5aaab17644d3661d3fcbcdf530e0`。実装側と別のF Cloudで新基点と新HEADをGCC 14.2.0、CMake 3.31.10のRelease frontend-onlyでビルドした。 [C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2657#issuecomment-8249630089) · [前回のF審査](https://github.com/wakairo/NewLang_Compiler/issues/2657#issuecomment-8249339531)

- 新HEADは旧HEAD `153e374e3817baf7fd973155c5ed95f81e603bf3` と新基点を親に持つ。旧基点 `433eedfc28f57312f1c04fab7fe5f99aa011eb0f` から旧HEADへの差分と、新基点から新HEADへの差分のstable patch-idは `cd59388516d5bc015d10e3ad718b5e8d3c8ed79f` で一致。差分の本文は同一でblob識別子と行番号のみが変わる。固定仕様・errataも一致した。
- 変更は `src/semantic_check.c` だけ。唯一の正本退出の型・値・post-stateと、関数通常列末尾のReturnを結び、その式の登録済みBODYが返した同じ実結果を確認する。旧formalの終端、新root・世代・governing Domain・元Allocationと全BackingRegionの照合を通す。 [前回固定の仕様・対照](https://github.com/wakairo/NewLang_Evidence/tree/a6e257ade8e7dc98f0495143f0681377d0de1392)
- 前回固定15本で新基点から変化したのは元の明示Returnの1本。CHECK／記名Cライブラリ生成で基点rc 3 `CUSTODY-RETURN-ORIGIN` から候補rc 0へ。通常C17実行ファイル派生も同じ変化。GCC・Clang 19.1.7の厳格C17・GCC ASan+UBSanで、Cライブラリと実行ファイルのそれぞれ入力1・7と3確保の全8成否組合せを各16/16。旧成功分の解放、新しい確保、0または7の値、成功時の新確保分の解放を観測した。通常tail三形と、#2660の改善を既に含む新基点で通る対照も維持した。
- 旧formal残留は `P5-SCOPE-OBLIGATION`、腕内別元e3は `CUSTODY-RETURN-ORIGIN`。明示の腕・複数退出・ループ、束縛済み値、ローカルブロックを含む追加6派生は全て先頭診断・既存出力・未作成出力の扱いが一致。
- 公開固定114本は両版ともCHECK受理104、指定C17／Cライブラリ生成受理103。判定・診断・拒否時の出力保全が一致。生成C/H 114ファイル中92はバイト一致、22はライブラリ先頭のコンパイラ識別ハッシュだけが異なる。公開114本のnative全件、束縛済み値や複数退出への一般化は今回の範囲外。
- 指定の自然CIはGitHubのrun/job情報で両runともattempt 1 success、PR HEAD完全SHA一致、計16/16 successを照合した。実行11枠のジョブログ原本で、仮合成の完全SHAをcheckoutし、Full・接頭辞指定なしで実行したことを照合した。実行枠の該当行を `results/ci-full-checkout.tsv` に保存した。 [Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/52936539315) · [Frontend reference](https://github.com/wakairo/NewLang_Compiler/actions/runs/52936539461)

## 復元

GCC 14.2、CMake 3.31、Python 3、GNU ld、Clang 19.1.7を使用。必要に応じてCMAKEとCLANGにパスを指定する。固定入力のハッシュは `INPUTS.sha256` に保全した。

~~~sh
git init f32-2661-ab00-evidence
git -C f32-2661-ab00-evidence remote add origin https://github.com/wakairo/NewLang_Evidence.git
git -C f32-2661-ab00-evidence fetch --no-tags --depth=1 origin refs/heads/archive/f2657-cycle32-2661-ab00de0b
git -C f32-2661-ab00-evidence checkout --detach FETCH_HEAD
cd f32-2661-ab00-evidence
sha256sum -c MANIFEST.sha256
gzip -t results/raw-logs.tar.gz
bash tools/build.sh /tmp/f32-2661-ab00-build
bash tools/replay.sh /tmp/f32-2661-ab00-build /tmp/f32-2661-ab00-replay
python3 -B tools/compare-public.py /tmp/f32-2661-ab00-replay > /tmp/f32-2661-ab00-public-output.tsv
cmp results/public-output.tsv /tmp/f32-2661-ab00-public-output.tsv
~~~
