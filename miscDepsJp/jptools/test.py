# -*- coding: UTF-8 -*-
"""JP smoke tests (MeCab, braille, JTalk).

unittest runs test *classes* in alphabetical order:

1. JpBrailleTests (test_translator2 initializes MeCab with user_dics)
2. JtalkPrepareTests / JtalkTests (jtalk_pipeline_probe expects base dictionary)
3. MecabTests (runTasks without then with user_dics)

See projectDocs/jp/tab-character-analysis.md (2026-06-11, PR #663).

The user dictionary (jtusr.dic) is rebuilt from jtusr.csv by
build_userdic.py with the x64 mecab-dict-index.exe prepared by
"scons jtalkSync". See projectDocs/jp/userdic.md.
"""

import unittest

import jpBrailleRunner
import jtalk_pipeline_probe
import jtalkPredicTest
import jtalkRunner
import mecabRunner


class JpBrailleTests(unittest.TestCase):
	def test_translator2(self):
		"""translator2（MeCab・マスあけ・引用符範囲）。パイプライン1番目。"""
		count, outfile = jpBrailleRunner.run_translator2()
		self.assertEqual(count, 0)

	def test_translator1(self):
		"""translator1（カナ→点字）。パイプライン3番目。"""
		count, outfile = jpBrailleRunner.run_translator1()
		self.assertEqual(count, 0)

	def test_eng2_grade1(self):
		"""eng2Harness の1級点字を検証（原文→translator2→translator1 と output 比較）。"""
		count, outfile = jpBrailleRunner.run_eng2_grade1()
		self.assertEqual(count, 0, "eng2 grade1: %d error(s). see %s" % (count, outfile))

	def test_translator_louis(self):
		"""translator_louis 単体: liblouis en-ueb-g2.ctb で英文を UEB G2 に変換。louis 未ビルド時はスキップ。"""
		count, outfile = jpBrailleRunner.run_translator_louis()
		self.assertEqual(
			count,
			0,
			"translator_louis: %d error(s). see %s (scons source required)" % (count, outfile),
		)

	def test_eng2_ueb_g2(self):
		"""eng2Harness の UEB 2級点字を検証（原文→translator2(louis)→translator1 と ueb_g2 比較）。louis 未ビルド時はスキップ。"""
		count, outfile = jpBrailleRunner.run_eng2_ueb_g2()
		self.assertEqual(count, 0, "eng2_ueb_g2: %d error(s). see %s" % (count, outfile))

	def test_eng2_us_g2(self):
		"""eng2Harness の US 2級点字を検証（原文→translator2(louis en-us-g2)→translator1 と us_g2 比較）。louis 未ビルド時はスキップ。"""
		count, outfile = jpBrailleRunner.run_eng2_us_g2()
		self.assertEqual(count, 0, "eng2_us_g2: %d error(s). see %s" % (count, outfile))

	def test_eng2_nabcc_regression(self):
		"""nabcc+2級併用の回帰テスト。nabcc=True で louis 2級パイプラインを実行し、クラッシュせず正常終了することを検証。louis 未ビルド時はスキップ。"""
		count, outfile = jpBrailleRunner.run_eng2_nabcc_regression()
		self.assertEqual(count, 0, "eng2_nabcc_regression: %d error(s). see %s" % (count, outfile))

	def test_bullet_braille_pattern(self):
		"""List bullet (•, U+2022) should map to U+2810 (dot 5) in braille (#723)."""
		import translator2

		for text, expected in [
			("•", "⠐"),
			("•項目", "⠐ ⠪⠒⠾⠩"),
			("• 項目", "⠐ ⠪⠒⠾⠩"),
			("• item", "⠐ ⠰⠊⠞⠑⠍"),
			("• 1番目", "⠐ ⠼⠁⠐⠥⠴⠿"),
		]:
			braille, _inpos, _outpos, _cursor = translator2.translate(text, unicodeIO=True)
			self.assertEqual(
				braille,
				expected,
				f"Bullet braille translation failed for {text!r}: expected {expected!r}, got {braille!r}",
			)

	def test_kansuji_nakaten_decimal(self):
		"""Distinguish Kansuji + middle dot decimals from repeated numeric signs (#778)."""
		import translator2

		for text, expected in [
			# Decimal cases (#778)
			("年一〇・八％", "⠞⠳ ⠼⠁⠚⠂⠓⠰⠏"),
			("〇・五倍", "⠼⠚⠂⠑⠐⠥⠃"),
			("一四・二％", "⠼⠁⠙⠂⠃⠰⠏"),
			("四七・七％", "⠼⠙⠛⠂⠛⠰⠏"),
			("二〇・一％", "⠼⠃⠚⠂⠁⠰⠏"),
			("一三・五％", "⠼⠁⠉⠂⠑⠰⠏"),
			("一・六％", "⠼⠁⠂⠋⠰⠏"),
			("〇・八％", "⠼⠚⠂⠓⠰⠏"),
			("〇・〇八％", "⠼⠚⠂⠚⠓⠰⠏"),
			("三・〇五％", "⠼⠉⠂⠚⠑⠰⠏"),
			("三・五割", "⠼⠉⠂⠑⠄⠓"),
			("一・二五倍", "⠼⠁⠂⠃⠑⠐⠥⠃"),
			("〇・五日", "⠼⠚⠂⠑⠇⠗"),
			("三・一四", "⠼⠉⠂⠁⠙"),
			# Non-decimal / repeated numeric sign cases
			("七・五・三", "⠼⠛⠼⠑⠼⠉"),
			("六・三・三制", "⠼⠋⠼⠉⠼⠉⠻⠃"),
			("二・二六事件", "⠼⠃⠼⠃⠋ ⠐⠳⠫⠴"),
			("五・一五事件", "⠼⠑⠼⠁⠑ ⠐⠳⠫⠴"),
			("二・三日", "⠼⠃⠼⠉⠇⠗"),
			("二・三人", "⠼⠃⠼⠉⠇⠴"),
		]:
			braille, _inpos, _outpos, _cursor = translator2.translate(text, unicodeIO=True)
			self.assertEqual(
				braille,
				expected,
				f"Kansuji nakaten decimal translation failed for {text!r}: expected {expected!r}, got {braille!r}",
			)

	def test_unknown_hiragana_choon(self):
		"""Unknown hiragana before 'ー' must not corrupt preceding morpheme or cursor positions."""
		import translator2

		for text, expected, expected_inpos in [
			("にゃんきーず", "⠈⠅⠴⠣⠒⠐⠹", [0, 1, 2, 3, 4, 5, 5]),
			("これはにゃんきーずです。", "⠪⠛⠄⠈⠅⠴⠣⠒⠐⠹⠐⠟⠹⠲", [0, 1, 2, 3, 4, 5, 6, 7, 8, 8, 9, 9, 10, 11]),
			("にゃんきー", "⠈⠅⠴⠣⠒", [0, 1, 2, 3, 4]),
			("きゃんきー", "⠈⠡⠴⠣⠒", [0, 1, 2, 3, 4]),
			("しゃんきー", "⠈⠱⠴⠣⠒", [0, 1, 2, 3, 4]),
			("ぎゃんきー", "⠘⠡⠴⠣⠒", [0, 1, 2, 3, 4]),
			("にゃんくー", "⠈⠅⠴⠩⠒", [0, 1, 2, 3, 4]),
			("にゃんごー", "⠈⠅⠴⠐⠪⠒", [0, 1, 2, 3, 3, 4]),
		]:
			for nabcc in (False, True):
				braille, inpos, outpos, cursor = translator2.translate(text, unicodeIO=True, nabcc=nabcc)
				self.assertEqual(
					braille,
					expected,
					f"Translation failed for {text!r} (nabcc={nabcc}): expected {expected!r}, got {braille!r}",
				)
				self.assertEqual(
					list(inpos),
					expected_inpos,
					f"Cursor map failed for {text!r} (nabcc={nabcc}): expected {expected_inpos!r}, got {list(inpos)!r}",
				)

	def test_kiki_and_youda_word_separation(self):
		"""Keep particles/suffixes attached to 危機-family words and attach ようだ/そうだ stems (libkuraji#18)."""
		import translator2

		for text, expected in [
			("危機を乗り越えた。", "⠣⠣⠔ ⠎⠓⠪⠋⠕⠲"),
			("危機的な状況", "⠣⠣⠟⠣⠅ ⠘⠺⠒⠈⠪⠒"),
			("機器間の通信", "⠣⠣⠡⠴⠎ ⠝⠒⠳⠴"),
			("義務化が進む", "⠐⠣⠽⠡⠐⠡ ⠹⠹⠽"),
			("当記事に", "⠞⠒ ⠣⠐⠳⠇"),
			("できるように", "⠐⠟⠣⠙⠜⠒⠇"),
			("静かなようだ", "⠳⠐⠹⠡⠅⠜⠒⠐⠕"),
			("美しいようだ", "⠉⠝⠩⠳⠃⠜⠒⠐⠕"),
			("雨が降るそうだ", "⠁⠿⠐⠡ ⠭⠙⠺⠒⠐⠕"),
		]:
			braille, _inpos, _outpos, _cursor = translator2.translate(text, unicodeIO=True)
			self.assertEqual(
				braille,
				expected,
				f"Word separation failed for {text!r}: expected {expected!r}, got {braille!r}",
			)

	def test_u00b7_middle_dot(self):
		"""U+00B7 MIDDLE DOT should translate identically to U+30FB (・) (#796)."""
		import translator2

		for sample in ("·", "A·B", "東京·大阪", "1·2"):
			expected_src = sample.replace("\u00b7", "・")
			for nabcc in (False, True):
				b_b7, in_b7, _, _ = translator2.translate(sample, unicodeIO=True, nabcc=nabcc)
				b_fb, in_fb, _, _ = translator2.translate(expected_src, unicodeIO=True, nabcc=nabcc)
				self.assertEqual(b_b7, b_fb, f"U+00B7 mismatch for {sample!r} (nabcc={nabcc})")
				self.assertEqual(
					list(in_b7),
					list(in_fb),
					f"U+00B7 inpos mismatch for {sample!r} (nabcc={nabcc})",
				)

	def test_morphs_to_string_empty_output_advances_inpos(self):
		"""Empty-output morphemes must advance the input position offset in morphs_to_string() (libkuraji#24)."""
		import translator2  # ty: ignore[import-not-found]

		def _m(hyouki, output):
			mo = translator2._t2.MecabMorph()
			mo.hyouki = hyouki
			mo.output = output
			return mo

		out, inpos2 = translator2._t2.morphs_to_string(
			[_m("😀", ""), _m("あいう", "アイウ")],
			"😀あいう",
			lambda s: None,
		)
		self.assertEqual(out, "アイウ")
		self.assertEqual(inpos2, [1, 2, 3])

	def test_romaji_long_vowels(self):
		"""Kunrei circumflex and Hepburn macron romaji long vowels emit dot 4 prefix (#806)."""
		import translator2  # ty: ignore[import-not-found]

		for text, expected in [
			("Tôkyô", "⠰⠠⠞⠈⠕⠅⠽⠈⠕"),
			("Tōkyō", "⠰⠠⠞⠈⠕⠅⠽⠈⠕"),
			("To\u0302kyo\u0302", "⠰⠠⠞⠈⠕⠅⠽⠈⠕"),
			("To\u0304kyo\u0304", "⠰⠠⠞⠈⠕⠅⠽⠈⠕"),
			("Ōsaka", "⠰⠠⠈⠕⠎⠁⠅⠁"),
			("Tōkyōノ", "⠰⠠⠞⠈⠕⠅⠽⠈⠕⠤⠎"),
			("私はTōkyōに住む", "⠄⠕⠳⠄ ⠰⠠⠞⠈⠕⠅⠽⠈⠕ ⠇ ⠹⠽"),
		]:
			braille, _inpos, _outpos, _cursor = translator2.translate(text, unicodeIO=True, nabcc=False)
			self.assertEqual(braille, expected, f"Romaji long vowel mismatch for {text!r}: got {braille!r}")

		b_nabcc, _, _, _ = translator2.translate("Tōkyō", unicodeIO=True, nabcc=True)
		self.assertEqual(b_nabcc, "⡞⠈⠕⠅⠽⠈⠕")
		b_osaka_nabcc, _, _, _ = translator2.translate("Ōsaka", unicodeIO=True, nabcc=True)
		self.assertEqual(b_osaka_nabcc, "⠈⡕⠎⠁⠅⠁")


class MecabTests(unittest.TestCase):
	def test_all(self):
		count = mecabRunner.runTasks(enableUserDic=False)
		self.assertEqual(count, 0)
		count = mecabRunner.runTasks(enableUserDic=True)
		self.assertEqual(count, 0)

	def test_user_dic_applied(self):
		"""User dictionary entry must actually win over the base analysis.

		The jtusr.csv sample word is split into several morphemes by the
		base dictionary and becomes a single morpheme (with the braille
		segmentation from the CSV) once jtusr.dic is loaded. This catches
		both load failures (incompatible dictionary) and entries that are
		never selected (context ID / cost mistakes).
		"""
		result = mecabRunner.probeUserDic()
		baseSize = result["base"][0]
		userSize, userReading, userBraille = result["user"]
		self.assertGreater(
			baseSize,
			1,
			"base dictionary should split the sample word: %r" % (result["base"],),
		)
		self.assertEqual(userSize, 1, "user dic entry not selected: %r" % (result["user"],))
		# The braille segmentation must match the harness.json entry for the
		# same word so that translator2 results do not depend on whether the
		# user dictionary is loaded.
		self.assertEqual(userReading, "ジセダイガタテンジピンディスプレイ")
		self.assertEqual(userBraille, "ジセダイガタテンジピン ディスプレイ")


class JtalkPrepareTests(unittest.TestCase):
	def test_all(self):
		count = jtalkPredicTest.runTasks()
		self.assertEqual(count, 0)


class JtalkTests(unittest.TestCase):
	def test_jtalk(self):
		ret = jtalkRunner.main(do_play=False, do_write=False, do_log=False)
		self.assertEqual(ret, 0)

	def test_jtalk_regression_menu_sentence(self):
		text = (
			"NVDAを操作する多くのコマンドでは、NVDA制御キーを押しながら他のキーを押します。\n"
			"初期状態ではInsertキーおよびテンキーのInsertキーの両方がNVDA制御キーとして使えます。\n"
			"NVDA+NまたはシステムトレイのアイコンでNVDAメニューが開きます。\n"
			"NVDAメニューには、NVDAの終了、設定、ヘルプ、その他の機能があります。\n"
			"タッチモードでは2本指2回タップでNVDAメニューが開きます。"
		)
		result = jtalk_pipeline_probe.probe_text(text, feature_limit=256)
		self.assertTrue(result["hasWave"])
		self.assertGreater(result["waveBytes"], 0)
		self.assertGreater(result["tokenCount"], 20)
		self.assertIn("nvda", result["prepared"].lower())

	def test_jtalk_digit_compound_twelve(self):
		"""12 must be synthesized as juu-ni, not digit-by-digit ichi-ni."""
		result = jtalk_pipeline_probe.probe_digit_compound("12")
		self.assertTrue(result["hasWave"])
		self.assertEqual(result["mecabTokenCount"], 2)
		self.assertTrue(
			result["digitMerged"],
			"njd_set_digit failed to merge 12; labels=%r" % result["labelsSnippet"],
		)

	def test_jtalk_long_unknown_run_feature_bounds(self):
		"""Security regression: MeCab feature slots are fixed 2000-byte
		heap buffers (mecab.py FELEN). A long unknown-word run is re-parsed
		character by character in Mecab_correctFeatures (PATTERN 1/2), so
		the corrected features must stay within the slot size instead of
		overflowing the heap. The braille pattern characters here expand to
		~14 kana each, which amplifies the reading the most.
		"""
		result = jtalk_pipeline_probe.probe_text("∫⣿♪" * 200)
		self.assertTrue(result["hasWave"])
		self.assertLess(
			result["maxFeatureLen"],
			2000,
			"corrected MeCab feature exceeded the fixed slot size: %r" % result["maxFeatureLen"],
		)


if __name__ == "__main__":
	unittest.main()
