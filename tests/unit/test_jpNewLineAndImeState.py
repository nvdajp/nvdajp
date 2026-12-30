# A part of NonVisual Desktop Access (NVDA)
# This file is covered by the GNU General Public License.
# See the file COPYING for more details.
# Copyright (C) 2026 NV Access Limited, NVDA Japanese Team

"""Unit tests for Japanese IME composition state cleanup and new-line reporting."""

import unittest
from contextlib import contextmanager
from unittest.mock import MagicMock, patch

import config
import editableText
from config.configFlags import TypingEcho

import NVDAHelper


@contextmanager
def _overrideConfig(section: str, key: str, value):
	conf = config.conf
	assert conf is not None
	prev = conf[section][key]
	conf[section][key] = value
	try:
		yield
	finally:
		conf[section][key] = prev


class _DummyEditable(editableText.EditableText):
	def makeTextInfo(self, position):
		info = MagicMock()
		info.bookmark = object()
		info.isCollapsed = False
		return info


class TestJpImeAndNewLineState(unittest.TestCase):
	def setUp(self):
		NVDAHelper.resetInputCompositionVariables()
		NVDAHelper.lastCompositionEndTime = None

	def tearDown(self):
		NVDAHelper.resetInputCompositionVariables()
		NVDAHelper.lastCompositionEndTime = None

	def test_compAttrSplitUsesLastTab(self):
		"""Tabs inside composition text must not raise ValueError when splitting compAttr."""
		with (
			patch.object(NVDAHelper.api, "getFocusObject", return_value=MagicMock()),
			patch.object(NVDAHelper.queueHandler, "queueFunction"),
			_overrideConfig("keyboard", "nvdajpEnableKeyEvents", False),
		):
			rc = NVDAHelper.nvdaControllerInternal_inputCompositionUpdate("a\tb\t001", 3, 3, 0)
		self.assertEqual(rc, 0)
		self.assertEqual(NVDAHelper.lastCompString, "a\tb")
		self.assertEqual(NVDAHelper.lastCompAttr, "001")
		self.assertTrue(NVDAHelper.lastHadCompAttr)

	def test_cancelledCompAttrWithKeyEventsDisabledResetsGlobals(self):
		"""Cancel path with nvdajpEnableKeyEvents=False must reset lastCompAttr."""
		NVDAHelper.lastCompString = "にほん"
		NVDAHelper.lastCompAttr = "000"
		NVDAHelper.lastHadCompAttr = True
		with (
			patch.object(NVDAHelper.queueHandler, "queueFunction") as mockQueue,
			_overrideConfig("keyboard", "nvdajpEnableKeyEvents", False),
		):
			rc = NVDAHelper.nvdaControllerInternal_inputCompositionUpdate("", -1, -1, 0)
		self.assertEqual(rc, 0)
		self.assertIsNone(NVDAHelper.lastCompAttr)
		self.assertIsNone(NVDAHelper.lastCompString)
		self.assertFalse(NVDAHelper.lastHadCompAttr)
		mockQueue.assert_called_once_with(
			NVDAHelper.queueHandler.eventQueue,
			NVDAHelper.handleInputCompositionEnd,
			"にほん",
			True,
		)

	def test_cancelledWithoutCompAttrResetsGlobals(self):
		"""Cancel path without compAttr must reset JP composition globals."""
		NVDAHelper.lastCompString = "abc"
		NVDAHelper.lastCompAttr = ""
		NVDAHelper.lastHadCompAttr = False
		with patch.object(NVDAHelper.queueHandler, "queueFunction") as mockQueue:
			rc = NVDAHelper.nvdaControllerInternal_inputCompositionUpdate("", -1, -1, 0)
		self.assertEqual(rc, 0)
		self.assertIsNone(NVDAHelper.lastCompAttr)
		self.assertIsNone(NVDAHelper.lastCompString)
		self.assertFalse(NVDAHelper.lastHadCompAttr)
		mockQueue.assert_called_once_with(
			NVDAHelper.queueHandler.eventQueue,
			NVDAHelper.handleInputCompositionEnd,
			"abc",
			True,
		)

	def test_compAttrEndWithSelectionMinusOneFallsThroughAndResets(self):
		"""Composition end carrying a tab separator must still reset globals and record end time."""
		NVDAHelper.lastCompString = "にほん"
		NVDAHelper.lastCompAttr = "000"
		NVDAHelper.lastHadCompAttr = True
		with (
			patch.object(NVDAHelper.time, "monotonic", return_value=123.45),
			patch.object(NVDAHelper.queueHandler, "queueFunction") as mockQueue,
		):
			rc = NVDAHelper.nvdaControllerInternal_inputCompositionUpdate("日本\t00", -1, -1, 0)
		self.assertEqual(rc, 0)
		self.assertIsNone(NVDAHelper.lastCompAttr)
		self.assertIsNone(NVDAHelper.lastCompString)
		self.assertFalse(NVDAHelper.lastHadCompAttr)
		self.assertEqual(NVDAHelper.lastCompositionEndTime, 123.45)
		mockQueue.assert_called_once_with(
			NVDAHelper.queueHandler.eventQueue,
			NVDAHelper.handleInputCompositionEnd,
			"日本",
		)

	def test_emptyLastCompStringDoesNotSetCompositionEndTime(self):
		"""An empty prior composition string must not open the 0.15s new-line suppression window."""
		NVDAHelper.lastCompString = ""
		NVDAHelper.lastCompAttr = "0"
		NVDAHelper.lastHadCompAttr = True
		with (
			patch.object(NVDAHelper.time, "monotonic", return_value=99.0),
			patch.object(NVDAHelper.queueHandler, "queueFunction"),
		):
			rc = NVDAHelper.nvdaControllerInternal_inputCompositionUpdate("", -1, -1, 0)
		self.assertEqual(rc, 0)
		self.assertIsNone(NVDAHelper.lastCompAttr)
		self.assertIsNone(NVDAHelper.lastCompString)
		self.assertIsNone(NVDAHelper.lastCompositionEndTime)

	def test_newLineAnnouncementRespectsStateAndMonotonicWindow(self):
		"""script_caret_newLine should check TypingEcho, lastCompAttr, and monotonic 0.15s window."""
		obj = _DummyEditable()
		gesture = MagicMock()

		def runCase(
			lastCompAttr,
			lastEndTime,
			now,
			typingEcho=TypingEcho.EDIT_CONTROLS.value,
			jpAnnounce=True,
		):
			NVDAHelper.lastCompAttr = lastCompAttr
			NVDAHelper.lastCompositionEndTime = lastEndTime
			with (
				patch.object(obj, "_hasCaretMoved", return_value=(True, MagicMock())),
				patch.object(editableText.time, "monotonic", return_value=now),
				patch.object(editableText.speech, "speakTextInfo"),
				patch("queueHandler.queueFunction") as mockQueue,
				_overrideConfig("keyboard", "speakTypedCharacters", typingEcho),
				_overrideConfig("language", "jpAnnounceNewLine", jpAnnounce),
			):
				obj.script_caret_newLine(gesture)
				return mockQueue.call_count

		self.assertEqual(runCase(None, None, 10.0), 1)
		self.assertEqual(runCase(None, None, 10.0, typingEcho=TypingEcho.OFF.value), 0)
		self.assertEqual(runCase("0", None, 10.0), 0)
		self.assertEqual(runCase(None, 10.0, 10.10), 0)
		self.assertEqual(runCase(None, 10.0, 10.15), 1)

	def test_compAttrEndWithSelectionMinusOneAndNoPriorStateRecordsEndTime(self):
		"""A tab-suffixed composition end with text must open the 0.15s window even without prior state."""
		with (
			patch.object(NVDAHelper.time, "monotonic", return_value=55.5),
			patch.object(NVDAHelper.queueHandler, "queueFunction") as mockQueue,
		):
			rc = NVDAHelper.nvdaControllerInternal_inputCompositionUpdate("日本\t00", -1, -1, 0)
		self.assertEqual(rc, 0)
		self.assertEqual(NVDAHelper.lastCompositionEndTime, 55.5)
		self.assertIsNone(NVDAHelper.lastCompString)
		mockQueue.assert_called_once_with(
			NVDAHelper.queueHandler.eventQueue,
			NVDAHelper.handleInputCompositionEnd,
			"日本",
		)

	def test_compAttrEndWithEmptyTextAndSelectionMinusOneDoesNotRecordEndTime(self):
		"""A tab-suffixed composition end with no text must not open the 0.15s window."""
		with (
			patch.object(NVDAHelper.time, "monotonic", return_value=66.0),
			patch.object(NVDAHelper.queueHandler, "queueFunction"),
		):
			rc = NVDAHelper.nvdaControllerInternal_inputCompositionUpdate("\t00", -1, -1, 0)
		self.assertEqual(rc, 0)
		self.assertIsNone(NVDAHelper.lastCompositionEndTime)
		self.assertIsNone(NVDAHelper.lastCompString)
