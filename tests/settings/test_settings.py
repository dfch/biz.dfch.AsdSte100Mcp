# Copyright (C) 2026 Ronald Rink, d-fens GmbH, http://d-fens.ch
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as published
# by the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.
#
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Tests for the Settings environment variables (issue #27)."""

import os
import unittest
from pathlib import Path
from unittest import mock

from pydantic import ValidationError

from biz.dfch.asdste100mcp.settings import Settings

_PREFIX = "ASDSTE100_MCP_"


def _settings(**env: str) -> Settings:
    """A Settings instance read from *env* only (no other ASDSTE100_MCP_ variable)."""
    clean = {k: v for k, v in os.environ.items() if not k.startswith(_PREFIX)}
    clean.update(env)
    with mock.patch.dict(os.environ, clean, clear=True):
        return Settings()


class TestSettingsEnvNames(unittest.TestCase):
    """Each field is read from ASDSTE100_MCP_<FIELD NAME>."""

    def test_use_asdste100_vocab(self):
        self.assertFalse(_settings(ASDSTE100_MCP_USE_ASDSTE100_VOCAB="false").use_asdste100_vocab)

    def test_use_asdste100_technical_words(self):
        self.assertTrue(_settings(ASDSTE100_MCP_USE_ASDSTE100_TECHNICAL_WORDS="true").use_asdste100_technical_words)

    def test_use_asdste100_rules(self):
        self.assertFalse(_settings(ASDSTE100_MCP_USE_ASDSTE100_RULES="false").use_asdste100_rules)

    def test_vocab_files(self):
        self.assertEqual([Path("/a.jsonl")], _settings(ASDSTE100_MCP_VOCAB_FILES="/a.jsonl").vocab_files)

    def test_rules_files(self):
        self.assertEqual([Path("/a.json")], _settings(ASDSTE100_MCP_RULES_FILES="/a.json").rules_files)

    def test_defaults(self):
        sut = _settings()

        self.assertEqual([], sut.vocab_files)
        self.assertTrue(sut.use_asdste100_vocab)
        self.assertFalse(sut.use_asdste100_technical_words)
        self.assertEqual([], sut.rules_files)
        self.assertTrue(sut.use_asdste100_rules)


class TestSettingsPathLists(unittest.TestCase):
    """VOCAB_FILES and RULES_FILES accept an os.pathsep-separated list or a JSON list."""

    def test_pathsep_separated(self):
        value = os.pathsep.join(["/a.jsonl", "/b.jsonl"])

        self.assertEqual([Path("/a.jsonl"), Path("/b.jsonl")], _settings(ASDSTE100_MCP_VOCAB_FILES=value).vocab_files)

    def test_single_path(self):
        self.assertEqual([Path("/a.json")], _settings(ASDSTE100_MCP_RULES_FILES="/a.json").rules_files)

    def test_json_list(self):
        sut = _settings(ASDSTE100_MCP_VOCAB_FILES='["/a.jsonl", "/b.jsonl"]')

        self.assertEqual([Path("/a.jsonl"), Path("/b.jsonl")], sut.vocab_files)

    def test_empty_string_is_empty_list(self):
        self.assertEqual([], _settings(ASDSTE100_MCP_VOCAB_FILES="").vocab_files)

    def test_empty_parts_are_ignored(self):
        value = f"{os.pathsep}/a.jsonl{os.pathsep}{os.pathsep}"

        self.assertEqual([Path("/a.jsonl")], _settings(ASDSTE100_MCP_VOCAB_FILES=value).vocab_files)

    def test_invalid_json_list_raises(self):
        with self.assertRaises(ValidationError):
            _settings(ASDSTE100_MCP_VOCAB_FILES='["/a.jsonl"')

    def test_list_in_code_is_unchanged(self):
        sut = Settings(vocab_files=[Path("/a.jsonl")], rules_files=["/b.json"])

        self.assertEqual([Path("/a.jsonl")], sut.vocab_files)
        self.assertEqual([Path("/b.json")], sut.rules_files)


if __name__ == "__main__":
    unittest.main()
