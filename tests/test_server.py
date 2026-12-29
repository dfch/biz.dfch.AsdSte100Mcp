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

"""Tests for the MCP server wiring (feat-23-empty-version-response, Phase 100).

Pins the ``initialize`` response's ``serverInfo.version``: it must equal the
installed ``biz-dfch-asdste100mcp`` distribution version (no version literal —
the test stays green across release bumps), and the ``__version__`` fallback
must keep the server constructible with a non-empty version when distribution
metadata is unavailable (``PackageNotFoundError``).
"""

import asyncio
import importlib
import unittest
from importlib.metadata import PackageNotFoundError, version as distribution_version
from unittest import mock

from mcp.client import Client

from biz.dfch.asdste100mcp import __version__, server
from biz.dfch.asdste100mcp.settings import Factory


class TestInitializeServerInfo(unittest.TestCase):
    """The initialize handshake's serverInfo.version pin (REQ-003)."""

    def setUp(self):
        # the in-memory handshake runs the server lifespan, which reads the
        # settings singleton (AGENTS.md, Factory gotcha)
        Factory.create_instance()

    def tearDown(self):
        # reset the singleton so later tests do not hit the "already created"
        # AssertionError (AGENTS.md, Factory gotcha)
        Factory._instance = None  # pylint: disable=protected-access

    def test_server_info_version_matches_installed_distribution(self):
        """The initialize response's serverInfo.version must be non-empty and match
        the installed distribution version."""

        async def _initialize_version() -> str:
            async with Client(server.mcp, mode="legacy") as client:
                info = client.server_info
                if info is None:
                    return ""
                return info.version

        reported = asyncio.run(_initialize_version())
        self.assertEqual(reported, distribution_version("biz-dfch-asdste100mcp"))
        self.assertTrue(reported)


class TestResolveVersion(unittest.TestCase):
    """The version-resolution helper in ``server.py``."""

    def test_resolves_installed_distribution_version(self):
        """The helper must report the installed distribution version, non-empty."""
        resolved = server._resolve_version()  # pylint: disable=protected-access
        self.assertEqual(resolved, distribution_version("biz-dfch-asdste100mcp"))
        self.assertTrue(resolved)

    def test_metadata_precedence_over_fallback_sentinel(self):
        """Live distribution metadata wins even when the fallback value differs.

        Patches the module's ``__version__`` fallback to a sentinel distinct
        from the installed version; the helper must still return the live
        metadata version. Fails if ``_resolve_version`` ever stops consulting
        ``importlib.metadata.version`` and returns the fallback unconditionally.
        """
        with mock.patch("biz.dfch.asdste100mcp.server.__version__", "FALLBACK-SENTINEL"):
            resolved = server._resolve_version()  # pylint: disable=protected-access
        self.assertEqual(resolved, distribution_version("biz-dfch-asdste100mcp"))
        self.assertNotEqual(resolved, "FALLBACK-SENTINEL")

    def test_falls_back_to_package_version_on_package_not_found(self):
        """With metadata raising PackageNotFoundError, the resolved version must be
        the module's fallback value (the patched sentinel), non-empty."""
        with mock.patch("biz.dfch.asdste100mcp.server.__version__", "FALLBACK-SENTINEL"):
            with mock.patch(
                "importlib.metadata.version",
                side_effect=PackageNotFoundError("biz-dfch-asdste100mcp"),
            ):
                resolved = server._resolve_version()  # pylint: disable=protected-access
        self.assertEqual(resolved, "FALLBACK-SENTINEL")
        self.assertTrue(resolved)

    def test_non_package_not_found_exceptions_propagate(self):
        """Only PackageNotFoundError falls back; any other exception propagates."""
        with mock.patch(
            "importlib.metadata.version",
            side_effect=RuntimeError("metadata backend failure"),
        ):
            with self.assertRaises(RuntimeError):
                server._resolve_version()  # pylint: disable=protected-access

    def test_server_constructs_with_fallback_version(self):
        """The module-level MCPServer must construct without crashing on the fallback path."""
        saved_mcp = server.mcp
        try:
            with mock.patch(
                "importlib.metadata.version",
                side_effect=PackageNotFoundError("biz-dfch-asdste100mcp"),
            ):
                importlib.reload(server)
            self.assertEqual(server.mcp.version, __version__)
            self.assertTrue(server.mcp.version)
        finally:
            # restore the original (fully registered) server object for later tests
            server.mcp = saved_mcp
