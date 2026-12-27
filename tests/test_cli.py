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

"""Tests for the CLI wiring (feat-3-agent-harness-bundle, Phase 110, REQ-003).

Pins the callback restructure: the server options stay on the app callback
(envvar bindings, defaults, the ``-h`` host alias included), the no-args
invocation still starts the server exactly as the old collapsed ``serve``
command did (asserted by mocking the server-start path -- never blocking on
stdio), and the ``harness-bundle`` subcommand dispatches and generates in a
tmp fixture repo.
"""

import os
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from typer.testing import CliRunner

from biz.dfch.asdste100mcp import cli
from biz.dfch.asdste100mcp.settings import Factory

runner = CliRunner()

# GitHub Actions sets FORCE_COLOR, so typer/rich color the CliRunner help
# output and split option names with ANSI escapes (e.g. "-\x1b[0m-transport")
_ANSI_ESCAPE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")


def strip_ansi(text: str) -> str:
    """Remove ANSI escape sequences so output assertions hold with and without forced color."""
    return _ANSI_ESCAPE.sub("", text)


class TestCliSurface(unittest.TestCase):
    """The two CLI surfaces: the server options on the callback, the harness-bundle command."""

    def test_help_lists_both_surfaces(self):
        """``--help`` must render the server options and the harness-bundle command."""
        result = runner.invoke(cli.app, ["--help"])

        self.assertEqual(result.exit_code, 0, result.output)
        for surface in ("--transport", "--host", "--port", "--env", "--file", "--rules-file", "harness-bundle"):
            with self.subTest(surface=surface):
                self.assertIn(surface, strip_ansi(result.stdout))

    def test_harness_bundle_help_renders(self):
        """``harness-bundle --help`` must render."""
        result = runner.invoke(cli.app, ["harness-bundle", "--help"])

        self.assertEqual(result.exit_code, 0, result.output)


class TestNoArgsStartsServer(unittest.TestCase):
    """The no-args (and server-option) invocations start the server via the callback."""

    def tearDown(self) -> None:
        # the callback calls Factory.create_instance(); reset the singleton so
        # later tests do not hit the "already created" AssertionError
        # (AGENTS.md, Factory gotcha)
        Factory._instance = None  # pylint: disable=protected-access

    def test_no_args_starts_stdio_server(self):
        """The no-args invocation must start the stdio server exactly as the old ``serve`` command did."""
        with mock.patch.object(cli.mcp, "run") as run:
            result = runner.invoke(cli.app, [])

        self.assertEqual(result.exit_code, 0, result.output)
        run.assert_called_once_with(transport="stdio")

    def test_sse_options_reach_the_server_start(self):
        """The transport/host/port options must reach the server start unchanged (SSE mode)."""
        with mock.patch.object(cli.mcp, "run") as run:
            result = runner.invoke(cli.app, ["--transport", "sse", "--host", "localhost", "--port", "1234"])

        self.assertEqual(result.exit_code, 0, result.output)
        run.assert_called_once_with(transport="sse", host="localhost", port=1234)

    def test_envvar_binding_reaches_the_server_start(self):
        """An ``ASDSTE100_MCP_*`` envvar must reach the server start with no CLI options."""
        with mock.patch.dict(os.environ, {"ASDSTE100_MCP_TRANSPORT": "sse"}):
            with mock.patch.object(cli.mcp, "run") as run:
                result = runner.invoke(cli.app, [])

        self.assertEqual(result.exit_code, 0, result.output)
        run.assert_called_once_with(transport="sse", host="localhost", port=8000)

    def test_dash_h_alias_binds_the_host_option(self):
        """``-h`` must bind ``--host`` (not help): its value must reach the server start."""
        with mock.patch.object(cli.mcp, "run") as run:
            result = runner.invoke(cli.app, ["--transport", "sse", "-h", "somehost"])

        self.assertEqual(result.exit_code, 0, result.output)
        run.assert_called_once_with(transport="sse", host="somehost", port=8000)


class TestHarnessBundleDispatch(unittest.TestCase):
    """The ``harness-bundle`` subcommand dispatches and generates in a tmp fixture repo."""

    def test_harness_bundle_generates_in_a_tmp_repo(self):
        """Dispatching ``harness-bundle`` in a tmp fixture repo must generate the bundle there."""
        with tempfile.TemporaryDirectory() as tmp:  # pylint: disable=consider-using-with
            tmp_path = Path(tmp)
            agent_dir = tmp_path / ".opencode" / "agent"
            agent_dir.mkdir(parents=True)
            (agent_dir / "demo.md").write_text("# Demo\n", encoding="utf-8")

            old_cwd = os.getcwd()
            os.chdir(tmp_path)
            self.addCleanup(os.chdir, old_cwd)

            result = runner.invoke(cli.app, ["harness-bundle"])

            self.assertEqual(result.exit_code, 0, result.output)
            bundle = tmp_path / "src" / "biz" / "dfch" / "asdste100mcp" / "data" / "harness_bundle.json"
            self.assertTrue(bundle.is_file())
            self.assertIn("Wrote 1 harness file(s)", strip_ansi(result.stdout))


if __name__ == "__main__":
    unittest.main()
