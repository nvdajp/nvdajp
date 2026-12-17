# システムテスト・CI カスタマイズ方針

**最終更新**: 2026-07-30
**対象ブランチ**: betajp（alphajp も原則準拠）

## 1. 基本原則

### 1.1 最小差分の原則

* upstream（nvaccess/beta）のファイルを変更する場合は、必要最小限の差分に留める
* JP 独自の追加は `# BEGIN JP PATCH` / `# END JP PATCH` で明示する（3 行以上の場合）
* 1〜2 行の変更は `# nvdajp` コメントでマークする
* JP 独自の新規ファイル（`jptools/` 配下など）にはマーカー不要

### 1.2 upstream 構造の尊重

* upstream のテスト分割・タグ構造・CI ワークフロー設計は、理由があってその形になっている
* むやみに構造を変更せず、JP 独自要件は「追加」で対応する
* upstream の設計意図が不明な場合は、コードコメントや PR 履歴から推測し、文書化する

### 1.3 テストの目的別分類

NVDA 日本語版は **OS ロケールに依存せず**、英語 Windows 上でも日本語 UI・日本語音声で動作する。
海外の日本語学習者や、英語 Windows を使う日本語話者もユーザーになりうる。
したがって「CI が英語 Windows だから」という理由だけでテストを除外すべきではない。

| 分類 | 説明 | CI 実行 | タグ |
|  ----- -  | --- - -- | ---- - ---- |  ------ |
| **汎用テスト** | ロケール非依存、upstream と共通 | ✅ 実行 | upstream のタグを維持 |
| **JP 追加テスト** | NVDA 日本語版の機能を検証。OS ロケール非依存 | ✅ 実行（原則） | なし（CI で通す） |
| **JP 環境依存テスト** | 日本語 OS ロケール・日本語 IME が必須 | ❌ CI では除外 | `skip_in_ci` |
| **フレーキーテスト** | CI インフラ（音声デバイス不在等）で不安定 | ❌ CI では除外 | `skip_in_ci` + 理由コメント |

**分類の考え方**:

```
NVDA 日本語版をインストールすれば動くか？
  ├── YES（OS ロケール問わず）→ JP 追加テスト。CI で通すのが目標
  └── NO（日本語 OS ロケール必須）→ JP 環境依存テスト。skip_in_ci
```

**具体例**:

| テスト | 分類 | 根拠 |
|  ------- -  | --- - -- | - ----- |
| WAIC aria-describedby | **JP 追加テスト** | JTalk が日本語を読めればパスする。OS ロケール不要 |
| chrome_link | **JP 追加テスト** | NVDA 日本語版の UI 文字列で判定。OS ロケール不要 |
| 記号発音（symbols） | **フレーキー** | 音声デバイス不在でタイムアウト。OS ロケールではない |
| 日本語 IME 入力 | **JP 環境依存** | 日本語キーボードレイアウト・IME が OS に必要 |
| 日本語点字（KGS） | **JP 追加テスト** | 点字ディスプレイ不要なら理論上 CI 可 |

## 2. ファイル別カスタマイズ方針

### 2.1 `.github/workflows/testAndPublish.yml`

**変更許可範囲**:

* upstream ジョブの削除（無効化は `if: false` で行い、元の条件をコメントで残す）

* upstream のテスト分割（`chrome_annotations`, `chrome_list` 等）をそのまま維持する
* JP 独自テストは新規タグ（`chrome_waic`）として追加し、独立したジョブで実行する

* `EXCLUDE_SYSTEM_TEST_TAGS` 環境変数の読み取りと `--exclude` への展開

test_waic_as_0029_01

```


* 複数候補を許容するアサーションの追加
**変更禁止**:

* upstream の期待値を JP 環境向けに無条件で変更
```python

# パターン1: 複数候補の許容
_asserts.strings_match_any(
    actualSpeech,

    message="Tab to button",

)

if "focus in app" in actualSpeech:
    actualSpeech, actualBraille = _NvdaLib.getSpeechAndBrailleAfterKey("tab")

    actualBraille = spy.get_last_braille()




# パターン3: リトライ（遅延解決対応）
actualSpeech, actualBraille = _NvdaLib.getSpeechAndBrailleAfterKey(READ_DETAILS_GESTURE)
    if actualSpeech.strip() != "No additional details":

        break

    _builtIn.sleep("0.5 seconds")

```

### 2.6 `tests/system/libraries/ChromeLib.py`

*

| ------ | ------ | -------- |

| `restarts_on_crash` | クラッシュ再起動テスト（CI 不安定） | upstream |
| `excluded_from_build` | ビルドから完全除外 | upstream |

### 3.2 CI でのタグ適用

EXCLUDE_SYSTEM_TEST_TAGS: restarts_on_crash skip_in_ci

*upShutdown
*e_annotations

*e_list
*e_table
*e_language
*e_roleDescription
*e_misc
*e_waic  # nvdajp: WAIC aria-describedby tests

*``
*

*
* **目的**: NVDA+K によるリンク先 URL の報告

*## 5.3 記号発音テスト（symbols）

* **CI での扱い**: 現在除外中

したがって、これらの `skip_in_ci` は**暫定措置**であり、根本原因を修正して CI で通すのが目標である。

## 6. 既知の問題と対応状況
*

* **影響**: Chrome テストが 0 件実行（`fakeTagToEnforceUsageOfInclude` のみ有効）
* **対応**: upstream の 8 分割を復元。JP 独自テストは `chrome_waic` として追加
*ステムテスト・CI 関連ファイルを変更する場合、以下を確認する:
*# 8. 参照文書
* `.github/instructions/review.instructions.md` — コードレビュー指示
