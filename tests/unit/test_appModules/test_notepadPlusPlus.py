# A part of NonVisual Desktop Access (NVDA)
# This file is covered by the GNU General Public License.
# See the file COPYING for more details.
# Copyright (C) 2026 NV Access Limited, NVDA Japanese Team

"""Unit tests for the Notepad++ appModule."""

import unittest
from unittest.mock import MagicMock

import NVDAObjects.window.scintilla as ScintillaBase
from appModules.notepadPlusPlus import AppModule, NppEdit
from NVDAObjects.inputComposition import CandidateItem, CandidateList, InputComposition


class TestNotepadPlusPlusOverlayClasses(unittest.TestCase):
	def setUp(self):
		self.appModule = AppModule.__new__(AppModule)

	def test_scintillaControl_getsNppEditOverlay(self):
		"""Actual Scintilla editor control should receive NppEdit at the front of clsList."""
		obj = MagicMock()
		obj.windowClassName = "Scintilla"
		obj.windowControlID = 0
		clsList = [ScintillaBase.Scintilla]

		self.appModule.chooseNVDAObjectOverlayClasses(obj, clsList)

		self.assertEqual(clsList[0], NppEdit)

	def test_scintillaControl_nonFirstInClsList_getsNppEditOverlay(self):
		"""ScintillaBase.Scintilla appearing after IAccessible classes should still receive NppEdit at index 0."""
		fakeIAccessibleScintilla = type("FakeIAccessibleScintilla", (), {})
		obj = MagicMock()
		obj.windowClassName = "Scintilla"
		obj.windowControlID = 0
		clsList = [fakeIAccessibleScintilla, ScintillaBase.Scintilla]

		self.appModule.chooseNVDAObjectOverlayClasses(obj, clsList)

		self.assertEqual(clsList[0], NppEdit)

	def test_imeVirtualObjects_doNotGetNppEditOverlay(self):
		"""IME virtual objects sharing the editor windowHandle must not receive NppEdit."""
		for imeCls in (InputComposition, CandidateList, CandidateItem):
			with self.subTest(imeCls=imeCls):
				obj = MagicMock()
				obj.windowClassName = "Scintilla"
				obj.windowControlID = 0
				clsList = [imeCls]

				self.appModule.chooseNVDAObjectOverlayClasses(obj, clsList)

				self.assertNotIn(NppEdit, clsList)
				self.assertEqual(clsList, [imeCls])

	def test_nonZeroControlID_doesNotGetNppEditOverlay(self):
		"""Scintilla controls with non-zero control ID should not receive NppEdit."""
		obj = MagicMock()
		obj.windowClassName = "Scintilla"
		obj.windowControlID = 100
		clsList = [ScintillaBase.Scintilla]

		self.appModule.chooseNVDAObjectOverlayClasses(obj, clsList)

		self.assertNotIn(NppEdit, clsList)
