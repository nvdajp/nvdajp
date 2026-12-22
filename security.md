# セキュリティ問題の報告

セキュリティ脆弱性の報告は GitHub の公開 issues, discussions や NVDA 日本語チームのメーリングリストで行わないでください。
NVDA日本語版については、メールの題名を「脆弱性の報告」として <https://www.nvda.jp/contact>t> に報告してください。
NVDA本家版については <info@nvaccess.org>g> に英語で報告してください。

脆弱性の報告については3営業日以内に返信します。
返信が届かない場合は再度ご連絡ください。

問題の性質と範囲をよりよく理解するために、なるべく以下の情報を含めてください。
ご報告をより迅速に検討するのに役立ちます。

* 問題の種類(サービス拒否、特権エスカレーションなど)
* 影響を受けるソースコードの場所(タグ/ブランチ/コミットまたはURL)
* 問題を再現するために必要な特別な設定
* 問題を再現するための具体的な操作の手順
* 概念実証または(可能な場合)脆弱性実証コード
* 問題の影響（攻撃者が問題を悪用して達成できることを含む）
* 問題を軽減するための潜在的な回避策
* 問題によって引き起こされる妥協の指標

NVDA で扱われるセキュリティ問題の例は [NVDA日本語版](https://github.com/nvdajp/nvdajp/security/advisories) および [NVDA本家版](https://github.com/nvaccess/nvda/security/advisories) GitHub セキュリティ勧告のページにあります。

Note for security researchers:
We are a small, not-for-profit organisation, dedicated to creating and freely providing the NVDA screen reader, which enables blind people around the world to access the PC, for free.
As such, we do not have a bug bounty program, however we will gratefully receive any reports of genuine issues.

## Security Advisory Group

NV Access is committed to maintaining the highest standards of security in NVDA. In line with this commitment, we have established a Security Advisory Group. This group plays a pivotal role in enhancing the security of NVDA.

Objectives and Functioning:

* The group is composed of dedicated users and security enthusiasts who volunteer their expertise.
* It focuses on identifying, analysing and resolving security issues in a collaborative manner.
* The group's contributions are instrumental in maintaining and elevating our security standards.
* Their insights and recommendations are directly incorporated into our development process, leading to more secure and reliable software.

We welcome participation from our user community. If you have a keen interest in security and wish to contribute, please [contact us](mailto:info@nvaccess.org).

## Response Timelines (SLAs)

* Acknowledgement and Triage: Within 3 business days of receipt.
* Assessment and remediation: NV Access is committed to investigating reported security vulnerabilities and taking appropriate action to protect NVDA users.
Timelines for assessment, mitigation and remediation will be determined on a case-by-case basis, taking into consideration the nature and complexity of the issue.
* Communication and coordinated disclosure: NV Access aims to work collaboratively with reporters to agree on reasonable remediation and disclosure timelines, and to keep reporters informed of progress and any significant changes to these timelines.
* Security Advisory: A security advisory will be published a week after the stable release of the patch.
The advisory will provide details of the vulnerability and mitigation steps if there are any.
