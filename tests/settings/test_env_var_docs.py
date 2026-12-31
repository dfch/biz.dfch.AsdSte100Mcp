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

"""Every ASDSTE100_MCP_* variable named in the docs is one the server reads (issue #27).

The `Settings` fields derive their environment variable names from the field
names (`env_prefix="ASDSTE100_MCP_"`), and the CLI binds three more with
`envvar=`. A renamed field silently renames its variable; this test fails
when a document still names the old one.
"""

import json
import re
import unittest
from pathlib import Path

from biz.dfch.asdste100mcp.settings import Settings

REPO_ROOT = Path(__file__).resolve().parents[2]
PACKAGE = REPO_ROOT / "src" / "biz" / "dfch" / "asdste100mcp"
_PREFIX = Settings.model_config["env_prefix"]
_NAME = re.compile(rf"\b{_PREFIX}[A-Z0-9_]*[A-Z0-9]\b")

DOCUMENTS = [
    REPO_ROOT / "README.md",
    REPO_ROOT / "AGENTS.md",
    REPO_ROOT / "server.json",
    PACKAGE / "settings.py",
    PACKAGE / "cli.py",
]


def _read_names() -> set[str]:
    """The variables the server reads: one per Settings field, plus the CLI `envvar=` bindings."""
    names = {f"{_PREFIX}{field.upper()}" for field in Settings.model_fields}
    names.update(re.findall(r'envvar="([A-Z0-9_]+)"', (PACKAGE / "cli.py").read_text(encoding="utf-8")))
    return names


class TestEnvVarDocs(unittest.TestCase):
    def test_read_names_include_the_settings_and_cli_variables(self):
        names = _read_names()

        self.assertIn("ASDSTE100_MCP_USE_ASDSTE100_TECHNICAL_WORDS", names)
        self.assertIn("ASDSTE100_MCP_VOCAB_FILES", names)
        self.assertIn("ASDSTE100_MCP_TRANSPORT", names)

    def test_documents_name_only_variables_the_server_reads(self):
        read = _read_names()

        for document in DOCUMENTS:
            with self.subTest(document=document.relative_to(REPO_ROOT).as_posix()):
                named = set(_NAME.findall(document.read_text(encoding="utf-8")))
                self.assertEqual(set(), named - read, "names the server does not read")

    def test_server_json_lists_every_variable_the_server_reads(self):
        manifest = json.loads((REPO_ROOT / "server.json").read_text(encoding="utf-8"))
        listed = {v["name"] for package in manifest["packages"] for v in package.get("environmentVariables", [])}

        self.assertEqual(_read_names(), listed)


if __name__ == "__main__":
    unittest.main()
