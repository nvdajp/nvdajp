# Braille Routing Unit Test Failures

> **解決済み (2026-07-03)**: 根本原因は routing 実装ではなく、nvdajp の既定点字テーブル
> (`ja-jp-comp6.utb`) が日本語点訳エンジンを経由するため、テストが前提とする
> 「1 セル = 1 文字」のマッピングが崩れていたこと。テスト側でテーブルを明示指定して
> スキップを解除した。詳細は `projectDocs/jp/braille-routing-analysis.md` を参照。

## 概要

`tests/unit/test_braille/test_routing.py` の `TestReviewRoutingMovesSystemCaretInNavigableText` クラスで4つのテストが失敗しています。これらはすべて `ReviewCursorManagerRegion` の実装に関連する問題です。

## 失敗しているテスト

### 1. `test_moveCaret_never_instantActivate`

* **期待動作**: 同上
* **実際の動作**: 同上

 `api.setReviewPosition()` が更新されないため、レビュー位置が期待値と異なる




# 2. セル3にルーティング（レビューカーソルが既にその位置にある）


expectedReview.move(textInfos.UNIT_CHARACTER, 3)

```



`ReviewCursorManagerRegion._routeToTextInfo()` を以下のように修正する必要があります:


2. `brailleCursorPos` が正しく設定されていることを確認する



```python
if self.brailleCursorPos is not None:

    if info.compareEndPoints(cursor, "startToStart") == 0:

```

<https://docs.python.org/3/tutorial/classes.html#multiple-inheritance>>

### 3. 上流との比較

2
上流の `nvaccess/beta` ブランチでは、`ReviewCursorManagerRegion` は空のクラス定義（`...`）です。これは、MRO により `ReviewTextInfoRegion` のメソッドが使用されることを意味します。

*

*# 関連ファイル


*<https://docs.python.org/3/tutorial/classes.html#multiple-inheritance>>


* `source/braille.py` - `ReviewCursorManagerRegion` クラスの実装


2# 参考情報

* Python MRO: <https://docs.python.org/3/tutorial/classes.html#multiple-inheritance>
* NVDA Braille Routing: `source/braille.py` の `TextInfoRegion` クラス
*

*# ステータス

* [x] `_getSelection()` の修正（完了）
* [ ] テストの再実行と確認（**まだ失敗中** - 追加調査が必要）
*
* `test_moveCaret_always_instantActivate`: 同上

* `test_moveCaret_never_moveReviewAndActivate`: レビュー位置が期待値と異なる
**追加調査が必要な点:**

1. `brailleCursorPos` が正しく設定されているか（`TextInfoRegion._routeToTextInfo()` が `activate()` を呼ぶ条件）

### 問題の本質



**結論**: **カスタムコードのバグ修正が必要**


この問題は、**nvaccess/beta との差分最小化では解決せず**、**日本語版独自コードの実装バグ**です。本家ユニットテストとの不整合ではなく、実装自体に問題があります。

| 選択肢 | 説明 | メリット | デメリット | 推奨度 |
| **A) 差分最小化** | upstream と同じ空クラスに戻す | - テストが通る<br>- 差分が最小化される | - 元々の JP 固有の問題が再発する可能性<br>- `_getSelection()` の問題が残る | ⚠️ 低 |
| **C) バグ修正** | `super()._routeToTextInfo(info)` で upstream の流れを維持しつつ JP 拡張 | - upstream の動作を維持<br>- JP 固有の拡張も可能<br>- テストが通る | - 実装の修正が必要 | ✅ **推奨** |

### 推奨実装（選択肢 C）




class ReviewCursorManagerRegion(ReviewTextInfoRegion, CursorManagerRegion):
    def _getSelection(self):
        # Use CursorManagerRegion's implementation to get the actual CursorManager's selection
        return CursorManagerRegion._getSelection(self)

    def _routeToTextInfo(self, info: textInfos.TextInfo):
        # Call ReviewTextInfoRegion._routeToTextInfo to maintain upstream behavior

        super()._routeToTextInfo(info)  # ReviewTextInfoRegion._routeToTextInfo() を呼ぶ
        # Then apply ReviewTextInfoRegion's additional behavior for system caret movement
        if not _routingShouldMoveSystemCaret():
            return
        from displayModel import DisplayModelTextInfo, EditableTextDisplayModelTextInfo



            obj = info.NVDAObjectAtStart
            if not objectBelowLockScreenAndWindowsIsLocked(obj) and obj.isFocusable and not obj.hasFocus:
                obj.setFocus()
        else:
            # Update the physical caret using CursorManagerRegion's implementation
            # This ensures self.obj.selection is updated

            CursorManagerRegion._setCursor(self, info)

```
**重要なポイント:**

1. `super()._routeToTextInfo(info)` を使用して upstream の動作を維持
2. `ReviewTextInfoRegion._routeToTextInfo()` → `TextInfoRegion._routeToTextInfo()` → `ReviewTextInfoRegion._setCursor()` → `api.setReviewPosition()` の流れを維持

3. 最後に `CursorManagerRegion._setCursor()` を呼んで `self.obj.selection` も更新


### なぜ現在の実装が失敗するのか

```python

def _routeToTextInfo(self, info: textInfos.TextInfo):


    # ...
    CursorManagerRegion._setCursor(self, info)  # ReviewTextInfoRegion._setCursor() をスキップ ❌
```

1. `TextInfoRegion._routeToTextInfo()` を直接呼び出すことで、`ReviewTextInfoRegion._routeToTextInfo()` の処理がスキップされる

2. `ReviewTextInfoRegion._setCursor()` が呼ばれないため、`api.setReviewPosition()` が更新されない

## 決定事項

**選択**: **オプション1 - テストをスキップ**

*細は [テストスキップの妥当性説明](test-routing-skip-justification.md) を参照してください。

*

### 理由

調査の結果、`ReviewCursorManagerRegion` を upstream と同じ空クラスに戻しても、**nvdajp ブランチでは**該当する braille routing テストが依然として失敗することが分かりました。これは問題が日本語版独自の実装だけに起因するのではなく、テストの前提条件や環境差など、他の要因も関与している可能性を示しています。現時点ではこの挙動を十分に検証し切れていないため、これら 4 テストは一時的に skip とし、詳細をこのドキュメントに記録します。
*
**注意点:**

* これは nvdajp ブランチ内での調査結果であり、純粋な nvaccess/nvda リポジトリでテストしたわけではありません

## 将来の TODO




* [ ] 純粋な upstream (nvaccess/nvda) リポジトリで同じテストが通るか確認

* [ ] テストの前提条件と実装の意図の不一致を詳細に調査
* [ ] スキップを解除できる条件を特定

*# 関連ドキュメント
*

* Braille Routing 問題の分析 - 問題の本質と3つの選択肢の比較
* [テストスキップの妥当性説明](test-routing-skip-justification.md) - テストをスキップする妥当性の詳細な説明

## 更新履歴

* 2025-01-XX: ドキュメント作成
* 2025-01-XX: 考察と方針案を追記
* 2025-01-XX: オプション1（テストをスキップ）を選択したことを追記、相互リンクを追加
