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

"""Tests for the `asdste100://harness-bundle` resource (`resources.harness_bundle.harness_bundle`).

Mirrors `tests/resources/test_version.py`'s structure and style
(real-content assertions, no patching): the resource serves the committed
on-disk bundle byte-identically, and the returned text parses to the full
file list. The bundle has no schema of its own, so the fail-fast guard on
every call is a plain `json.loads` (exercised implicitly here -- a malformed
packaged file would raise `json.JSONDecodeError`, not return silently).
"""

import hashlib
import json
import unittest
from pathlib import Path
from typing import Any

from biz.dfch.asdste100mcp.resources.harness_bundle import harness_bundle

#: The repository root (this file lives at ``tests/resources/test_harness_bundle.py``).
_REPO_ROOT = Path(__file__).resolve().parents[2]

#: The committed on-disk bundle the resource must serve byte-identically.
_BUNDLE_PATH = _REPO_ROOT / "src" / "biz" / "dfch" / "asdste100mcp" / "data" / "harness_bundle.json"


class TestHarnessBundleResource(unittest.TestCase):
    """Tests for the `harness_bundle` resource function."""

    def test_returns_the_on_disk_bundle_byte_identically(self):
        """Against the real, committed packaged data file, without any patching."""
        expected = _BUNDLE_PATH.read_text(encoding="utf-8")

        result = harness_bundle()

        self.assertEqual(result, expected)

    def test_json_loads_parses_to_the_full_file_list(self):
        """The returned text must parse to `{"instructions", "files"}` with every file entry self-consistent."""
        payload: dict[str, Any] = json.loads(harness_bundle())

        self.assertEqual(list(payload.keys()), ["instructions", "files"])
        self.assertTrue(payload["instructions"].strip())
        files = payload["files"]
        self.assertGreater(len(files), 0)
        paths = [entry["path"] for entry in files]
        self.assertEqual(paths, sorted(paths))
        for entry in files:
            with self.subTest(path=entry["path"]):
                self.assertEqual(list(entry.keys()), ["path", "sha256", "content"])
                self.assertEqual(
                    entry["sha256"],
                    hashlib.sha256(entry["content"].encode("utf-8")).hexdigest(),
                )


if __name__ == "__main__":
    unittest.main()
