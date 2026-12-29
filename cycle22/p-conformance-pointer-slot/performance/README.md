# 第22回 Track P ポインタ保持場所の追試

Track Tが編集途中の公開入力3件で観測したCPU時間差を、同じ基線と固定版に実験版を加えて再測定した。入力は元の公開資料から復元したもので、`plan.json` にSHA-256を記載した。[公開入力の復元元](https://github.com/wakairo/NewLang_Evidence/blob/7942da1427f09e40ea961d8c5c45e5303eaac4e8/archive/cycle21-sets/five.py#L62)

| 版 | ソースコミット | ツリー |
| --- | --- | --- |
| 基線 | `fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79` | `f8bd437951551cc14740572808b235bf7a529897` |
| 固定版 | `c222b1a9a62d7f00013fcd9ea4a7540673b68c24` | `9ca675006effd5f9bd80b769fea5a3efcd9b8632` |
| 実験版 | `d6df8a712c19ec1f976c7786e97aba28cb792a2a` | `0f72d27d282216eec5267d9c55a51831eebb1400` |

実験版では、通常の束縛を調べる際に型の種類で先に絞り、ポインタの書換えを裏付ける走査は現在値と宣言時の値のどちらかに差がある場合に限った。実際の書換えを扱う場合のroot、slotのincarnation、分岐の照合条件は固定版と同じ。特定の入力に合わせた分岐は設けていない。

## 再実行

3版ともGCC 14.2.0を用いたフロントエンドのみのReleaseビルド。`plan.json` に実行した各バイナリのSHA-256を記録した。Python 3.12.14で、ここにある `pair.py` とTrack Tの `measure-public.py` を使った。

```sh
cmake -S "$source_dir" -B "$build_dir" -DCMAKE_BUILD_TYPE=Release -DNEWLANG_FRONTEND_ONLY=ON -DCMAKE_C_COMPILER=/usr/bin/gcc-14
cmake --build "$build_dir" --target newlangc --parallel 1
measurement_dir=$(mktemp -d)
cp "$evidence_dir/pair.py" "$measurement_dir/"
PYTHONDONTWRITEBYTECODE=1 python3 "$measurement_dir/pair.py" "$evidence_dir" "$base_newlangc" "$fixed_newlangc" "$trial_newlangc"
```

再計測は入力ごとに基線→固定版→実験版と、その逆順を逐次実行した。各実行は別々の空ディレクトリを使い、仮想メモリ4 GiB、CPU 150秒、壁時計180秒を上限とした。`runs.jsonl` にLinux `wait4` のuser+sys CPU時間、最大RSS、診断、`lib.*` のSHA-256を記録した。`summary.json` は各版2回の中央値。共有ホストではLLVM Debugの全件試験も並行していた。CPU時間の差はこの条件での観測値であり、負荷の影響は切り分けていない。

## 適合性

固定の17入力は全件でCHECKとC17の結果が一致した。固定版と実験版の結果は受理9件、拒否8件で、失敗時の先頭診断と名前付き出力の保持も一致した。受理例の生成Cは9件すべてバイト一致。GCC 14.2.0とClang 23.1.3でO0、O2、ASan+UBSanを各1回、実験版のネイティブ実行54件が通った。`local_root_checked_c.integration` と `node_link_source.integration` の2件も通った。`conformance/` に照合結果を記録した。固定入力と期待値は上位の `inputs/` および `exercise.py` を参照。

## 公開3入力の測定結果

| 入力と入口 | 基線CPU秒 | 固定版CPU秒 | 実験版CPU秒 | 各順序の実験版のCPU差（固定版比） |
| --- | ---: | ---: | ---: | --- |
| `r20-L1-403-12` CHECK拒否 | 26.382 | 24.783 | 26.612 | +17.2%、−1.4% |
| `r18-L06-68` CHECK受理 | 1.566 | 1.597 | 1.447 | −20.7%、+2.5% |
| `r19-L01-298-9` Cライブラリ生成 | 28.850 | 30.753 | 26.988 | −12.1%、−12.4% |

18回とも入出力の成否と先頭診断は一致した。重い拒否で得た先頭エラーは `SPAN-ELEMENT-BOUNDS`（404行目）。各順序でのRSSの差は小さい。Cライブラリ生成は実験版が両順序で短縮した。2件のCHECKは順序により時間差の符号が変わり、再現する短縮は確認できなかった。今回の計測では、先行するTrack Tの重い拒否で観測された固定版の46–50%増加も揃わなかった。

`summary.json` の `equal_outcomes_and_outputs` は生成物の生ハッシュまで比較するため、Cライブラリの行は `false` になる。`lib.c` と `lib.h` の先頭コメントには生成元コンパイラのソースIDが入る。3版をそれぞれ再生成して計測時の生SHA-256との一致を確認し、そのIDを含む1行だけを除いた内容は、3版のC実装同士もヘッダ同士もバイト一致した。再生成と比較の手順は `compare-library.py`、両方のハッシュは `library-comparison.json` にある。

## Cライブラリ生成の資源カウンタ付き再測定

`r19-L01-298-9` を同じ3バイナリで再度、正順と逆順に1回ずつ逐次測定した。`library-resources.jsonl` に6回の個票、`measure-library-resources.py` に測定手順を記録した。CPU affinityは固定せず、このCloudの有効範囲はCPU 0–4、cgroupのCPU上限は4相当。各測定中にcgroup全体でCPU throttlingが記録された。`cpu.pressure` はこの環境に存在しなかった。

| 版 | CPU中央値（秒） | user中央値（秒） | sys中央値（秒） | 壁時計中央値（秒） | RSS中央値（KiB） |
| --- | ---: | ---: | ---: | ---: | ---: |
| 基線 | 35.557 | 31.638 | 3.919 | 41.619 | 1,096,822 |
| 固定版 | 33.493 | 30.509 | 2.984 | 40.485 | 1,096,916 |
| 実験版 | 35.092 | 31.707 | 3.386 | 41.620 | 1,096,748 |

実験版は固定版に対しCPUが正順+2.0%、逆順+7.7%。user単独も+2.4%、+5.5%で、最初に観測した短縮は今回の再測定で再現しなかった。major faultは基線の逆順の1回だけで観測され、固定版と実験版の4回はいずれも0。minor faultの範囲は6回で277,632〜277,650。固定版に対する実験版の速度上の採用理由は、今回の測定では確定しなかった。
