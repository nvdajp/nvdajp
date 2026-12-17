# libkuraji: 日本語点訳エンジンの分離・ライブラリ化計画

**状態（2026-07-06）: フェーズ 1〜3 完了。** 日本語点訳エンジンは独立リポジトリ [nishimotz/libkuraji](https://github.com/nishimotz/libkuraji)（BSD 3-Clause）に分離され、nvdajp はそのベンダーコピーを利用する構成に移行済み。以下は分離前の設計時点の記述を含む（経緯として保持）。現状の詳細は「6. 完了状態のまとめ」を参照。

## 1. 現状の整理（nvdajp と libkuraji の関係）

### 1.1 libkuraji の現在の実体

* テストランナーは `miscDepsJp/jptools/harness.py` 等で、libkuraji の JSON を読み込んで nvdajp 内のエンジンを検証している。

  * `translator2` は同居する `mecab.py`（python-jtalk 由来の MeCab ラッパー）と JTalk 辞書（`jtalk/dic`）に依存する。

> 上記は分離前の結合状態。現在は `translator1.py` / `translator2.py` / `_nvdajp_unicode.py` が薄い互換シムに置き換わっており、呼び出し元（louisHelper.py / jpBrailleViewer.py）は無変更のまま libkuraji に委譲する。
>
### 1.3 目指す関係

### ゴール

* **テストの独立化**: libkuraji リポジトリ単体でテストスイートが完結する（テストデータはすでに libkuraji 側にある）。（達成: MeCab 出力の録画・再生方式で 2219 テストが MeCab なしで完結）

---

2 nvdajp 組み込み時は、JTalk 側の `mecab.py` ＋ JTalk 辞書をアダプター経由で注入する（辞書・DLL の二重持ちなし、読み・マスあけの挙動も現行と一致）。
* `mecab.py` と辞書ビルド（`jptools` の辞書関連）を libkuraji 側へ移し、JTalk（音声合成）が libkuraji の MeCab に依存する形に逆転させる。
### 辞書アセットの扱いと「辞書契約」

1. **拡張フィールド**: `mecab_to_morphs` は feature 行の第 13 フィールド（`ar[12]`）を「点訳表記」として読む。これは nvdajp が辞書ビルド時に追加した独自フィールドで、標準の ipadic / unidic には存在しない（無い場合は読みフィールドにフォールバックする）。
このため方針を次のとおりとする:
---
* libkuraji はすでに **BSD 3-Clause（Copyright 2019,2023 Takuya Nishimoto）** を宣言済みであり、新規リポジトリのライセンス選定は実質決着している。
## 4. 開発ロードマップ（フェーズ分け）— 全完了




```
### フェーズ 1: nvdajp 内部での結合度低下（低リスク）— 完了 (PR [#685](https://github.com/nvdajp/nvdajp/pull/685), 2026-07-05)





* 現行の harness テスト（`jptools/harness.py` 等）が引き続き通ることを CI で確認する。


### フェーズ 2: libkuraji リポジトリへの移管とパッケージ化 — 完了 (2026-07-05, [nishimotz/libkuraji](https://github.com/nishimotz/libkuraji))

* translator1/2（リファクタリング後）を libkuraji リポジトリへ移し、`pyproject.toml`・CLI エントリポイントを整備する。
### フェーズ 3: nvdajp からの利用切り替え — 完了 (PR [#686](https://github.com/nvdajp/nvdajp/pull/686), 2026-07-06)

* `louisHelper.py` と `gui/jpBrailleViewer.py` の import を切り替え、JTalk の `mecab.py` をアダプターとして注入する。
* **教訓**: 分離作業で `kana.py` が harness.json のカバー範囲外の文字（ヘブライ文字等）を読み飛ばす退行が発生し、点字カーソルのルーティング（1 入力文字 = 1 出力セルの位置対応）が壊れた。原因は旧 `translator1.py` が未知文字を `□` プレースホルダーとして 1:1 対応を保っていたのに対し、書き直し版が単純にスキップしていたこと。nvdajp の既定点字テーブル `ja-jp-comp6.utb` は全テキストが translator2 経由になる（`louisHelper.py` の JP パッチ）ため、日本語以外のテキストでも回帰が波及する。libkuraji 側で `d9f662f` により修正済み。**クリーンルーム書き直しの際は、テストコーパスに無い入力（他言語スクリプト等）のフォールバック挙動を旧実装と突き合わせる**ことが必要。

* **フェーズ 4.3（完了, 2026-07-06）**: CI での `mecab-dict-index` フルビルド。当初 [nishimotz/libopenjtalk](https://github.com/nishimotz/libopenjtalk) を使う想定だったが、これは nvdajp が実際に使う MeCab ソースとは別系統で、UTF-8 の `rewrite.def` 解析が壊れることが判明したため不採用。nvdajp が実際にビルドしているソース（`miscDepsJp/include/python-jtalk/libopenjtalk/mecab`。Open JTalk フォーク、BSD 系）を `src/mecab-src/` にベンダーし、`.github/workflows/build-dic.yml`（Windows + `ilammy/msvc-dev-cmd`）で `mecab-dict-index.exe` のビルド → 辞書ビルド → ユーザー辞書ビルドまで CI で検証。**教訓**: nvdajp 内には MeCab ソースのコピーが 2 箇所あり（`miscDepsJp/jptools/jtalk/...` と `miscDepsJp/include/python-jtalk/...`）、前者はクリーンビルドすると現行 MSVC で `error C2593`（演算子のあいまいさ）になる古い未使用コピーだった。実際のビルド（`jtalkSync`）は後者（`/D MECAB_STATIC` フラグ付き）をコンパイルしてから前者へコピーしているだけで、nvdajp の実ビルドが「毎回 git clone からでも成立する」という前提を軽視して誤った結論を出しかけた。

* **フェーズ 4.5（完了, 2026-07-06。既定を `prebuilt` に再改定, 2026-07-06）**: nvdajp の `jtalkSync` が任意でフェーズ 4.4 の成果物に依存できるようにする。**方針は `projectDocs/jp/vendor-submodules.md`（「辞書のビルド時取得（方針転換）」節）に記録済み**: `jtalkDicSource`（scons 変数、`miscDepsJp/jptools/jtalk-dic-version.txt` に pin されたタグ＋SHA256）で `prebuilt`（既定・署名ビルド含む全ビルドが対象）と `local`（辞書開発用の明示オプトイン）を切替え。チェックサム不一致時はローカルへの黙ったフォールバックをせずビルド失敗とする。`PREBUILT_SOURCE` マーカーで再実行時のべき等性（再ダウンロードしない）を確保。既定変更の理由: JTalk の利用シェアが OneCore 音声の数分の一まで縮小しており、`bep-eng.dic` 網羅性低下の実害よりビルド時間短縮のメリットを優先。
  * **教訓（重要）**: 当初 `bep-eng.dic` 除外による `MecabTests` 245 件回帰を確認したが、原因は `bep-eng.dic` 不在そのものではなく、代替エントリの実装不備だった。(1) 追加した語彙エントリの表記を半角 ASCII のままにしていたため、`text2mecab_convert()` が入力を全角に変換する仕様と食い違い、絶対にマッチしない死んだエントリになっていた（`_to_mecab_surface()` で全角化して解決）。(2) 複合語 `pokémon go` を 1 語のエントリにしたため分かち書き境界情報を失っていた（2 語に分割して解決）。**CI がビルドした成果物を実際にダウンロードして検証しないと、ローカルビルドとの差異を見落とす**ことも判明（libkuraji-jtalk-dic v1.0.1 で発覚）。`libkuraji-jtalk-dic` v1.0.2 で `mecabHarness.json` コーパス 0 件不一致・JP smoke tests 全緑を、実際にダウンロードしたリリース成果物で確認済み。pin を v1.0.2 に更新済み。
## 5. 関連ドキュメントと参照


* [日本語点字テーブルの関係整理 (braille-tables-relationship.md)](braille-tables-relationship.md)

---

| libkuraji リポジトリ（BSD 3-Clause, CI 付き） | 完了 |

| kana.py（translator1 相当のクリーンルーム書き直し） | 完了（全 515 テストパス） |
| translator2 の BSD 移管 | 完了（著作権者許諾済み） |

| nvdajp のベンダー切替え（`source/libkuraji/`） | 完了 |

| MeCab フィクスチャ再生方式（`mecabFixture.json`） | 完了 |
| README（使い方・解析器契約・辞書契約） | 完了 |
| NABCC モード | 完了 |
| `libkuraji-jtalk-dic`: ビルドレシピ抽出・ユーザー辞書汎用化 | 完了（フェーズ 4.1〜4.2） |
| nvdajp `jtalkSync` のプリビルド依存化 | 完了（フェーズ 4.5、`jtalkDicSource=prebuilt`） |

* **`kuraji` CLI のスタンドアロン化**: フェーズ 4 全体（4.1〜4.5）が完了したことで `kuraji` CLI は nvdajp 抜きでも `libkuraji-jtalk-dic` のビルド済み辞書があれば実際の日本語文（漢字かな交じり文）を点訳できる状態になった。CLI 側に辞書取得の便宜（`--dic-dir` 指定の簡易化やダウンロード補助等）を足すかは今後の任意課題。
* roadmap.md のタスク 2.9b を完了として更新する。
