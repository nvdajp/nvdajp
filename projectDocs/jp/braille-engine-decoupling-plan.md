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





## 5. 関連ドキュメントと参照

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
