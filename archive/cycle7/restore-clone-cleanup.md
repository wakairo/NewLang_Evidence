# 第7回の一時復元領域の整理（Track C）

2026-12-23 UTC。Evidence の `archive/cycle7-20261224` を取得して検証した、独立したC所有の一時clone5つを対象とする。GitHub 上の `f0ab466ff9c3f653c7040366540d0d8e137b27b4` から各対象commitに到達でき、各cloneは検証後の変更・追加ファイルがなく、alternates もない。 [保存先](https://github.com/wakairo/NewLang_Evidence/tree/f0ab466ff9c3f653c7040366540d0d8e137b27b4/archive/cycle7)

| 一時clone | 固定commit | tree | `du -B1` | path数 |
| --- | --- | --- | ---: | ---: |
| `restore` | `f51d28be68ffaf61ba36347c29102a21a562e843` | `60110a45b05b8068e74410a7bf0463702911b7b0` | 262,144 | 61 |
| `restore-b-82866f5` | `82866f5257be505ab76801de422431f0ab9525e6` | `0bad0cb746c0ac922899c7eba7bab0ca3d87029b` | 1,798,144 | 59 |
| `restore-b-199333f` | `199333f667439bc52f6c4f46d79d174b97971c24` | `d208fe55204fb51409d359b7d87ec34f59d8ee26` | 1,826,816 | 64 |
| `restore-c-00949d5` | `00949d50e92f7f1f78a50dc546aa019b0c334bf8` | `ee206a62601afdbcc8da263f78726ae13b827a06` | 2,908,160 | 100 |
| `restore-t-f0ab466` | `f0ab466ff9c3f653c7040366540d0d8e137b27b4` | `4238af2ec723bb17d2832652e7d4e38e032b8462` | 2,936,832 | 104 |

削除予定の合計は9,732,096 bytes・388 paths。保存時の独立復元では、Cの基線4ファイル、Bの現main基線7ファイルと旧頭再測定3ファイル、通常関数の28ファイルと4チェックサム表・索引、Tの通常PR計測2ファイルを照合済み。 [Cの基線](c-baseline/README.md) · [Bの基線](b-join-baseline/README.md) · [Bの旧頭再測定](b-stage-b-replay/README.md) · [通常関数](c-call-5377f2/README.md) · [Tの計測](t-first-pr/README.md)

23:38:45 UTC に5つの一時cloneを削除して不在を確認した。実行直前と直後の空きは11,951,566,848→11,961,294,848 bytes、空き inode は1,554,948→1,555,341。 [削除記録](restore-clone-cleanup.json)
