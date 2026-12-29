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

"""Tests for the ``harness-bundle`` generator (feat-3-agent-harness-bundle, Phase 110).

Pins the REQ-002 generator contract:

* **Determinism** -- two generations over an unchanged tree are
  byte-identical (no timestamps; ``json.dumps(indent=2, ensure_ascii=False)``
  + trailing newline), both in the pure generator and end-to-end over a tmp
  fixture.
* **Enumeration completeness** -- every ``*.md`` under exactly
  ``.opencode/{agent,command,skill}/`` appears, sorted by the
  ``.opencode/``-relative ``path``; a tmp fixture gains a nested file and the
  generated bundle contains it with the correct ``sha256``.
* **File-count pin** -- the current tree carries exactly 8 harness files
  (update this test in the same commit as any harness content change).
* **Exclusions** -- ``node_modules/``, ``package.json``/
  ``package-lock.json``, and a top-level stray ``*.md`` never appear (the
  strays warn on stderr, at most one warning per stray top-level entry,
  carrying its recursive markdown count).
* **Shape and ordering** -- the bundle is ``{"instructions", "files":
  [{"path", "sha256", "content"}]}`` with ``instructions`` present,
  non-empty, and the module constant verbatim; each ``sha256`` is the hex
  digest of the UTF-8 bytes of its ``content``.
* **Usage error** -- a missing ``.opencode/`` directory, a scoped file that
  is not decodable as UTF-8, and an unwritable/uncreatable bundle output
  path are each exit 2, nothing written, no traceback.
* **Directory creation** -- the first run creates a missing output
  directory (``data/`` does not exist on a fresh checkout).
* **Silent skip** -- an absent scoped subdirectory contributes nothing.
* **Drift pin** -- the committed bundle is byte-identical to a fresh
  in-memory generation over the current tree (the
  ``asdste100-harness-bundle`` hook's own regenerate step, minus the write).
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from typing import Any

from click.testing import Result
from typer.testing import CliRunner

from biz.dfch.asdste100mcp.cli import app
from biz.dfch.asdste100mcp.harness_bundle import (
    INSTRUCTIONS,
    _stray_markdown_warnings,
    generate_bundle_text,
)

runner = CliRunner()

#: The repository root (this file lives at ``tests/test_harness_bundle.py``).
_REPO_ROOT = Path(__file__).resolve().parents[1]

#: The bundle's own path, relative to the repo root (the packaged-data
#: convention, read back by the ``asdste100://harness-bundle`` resource).
_BUNDLE_RELPATH = Path("src") / "biz" / "dfch" / "asdste100mcp" / "data" / "harness_bundle.json"


class TestGenerateBundleTextCurrentTree(unittest.TestCase):
    """The pure generator over the real repo tree (read-only; the tree is never mutated)."""

    def _bundle(self) -> dict[str, Any]:
        text, _ = generate_bundle_text(_REPO_ROOT / ".opencode")
        payload: dict[str, Any] = json.loads(text)
        return payload

    def test_file_count_pin(self):
        """The current tree carries exactly 8 harness files -- update in the same commit as any harness change."""
        payload = self._bundle()

        paths = [entry["path"] for entry in payload["files"]]

        self.assertEqual(
            paths,
            [
                "agent/ste100-review.md",
                "agent/ste100-rewrite.md",
                "command/release.md",
                "command/ste100-review.md",
                "command/ste100-rewrite.md",
                "skill/release-process/SKILL.md",
                "skill/ste100-review/SKILL.md",
                "skill/ste100-rewrite/SKILL.md",
            ],
        )

    def test_top_level_and_file_entry_shape(self):
        """The top level and every entry must carry exactly the pinned keys."""
        payload = self._bundle()

        self.assertEqual(list(payload.keys()), ["instructions", "files"])
        for entry in payload["files"]:
            with self.subTest(path=entry["path"]):
                self.assertEqual(list(entry.keys()), ["path", "sha256", "content"])

    def test_paths_are_sorted(self):
        """The ``files`` array must be sorted by the ``.opencode/``-relative ``path``."""
        payload = self._bundle()

        paths = [entry["path"] for entry in payload["files"]]

        self.assertEqual(paths, sorted(paths))

    def test_sha256_and_content_match_the_tree(self):
        """Each ``content`` must be the file's verbatim text; each ``sha256`` the hex digest of its UTF-8 bytes."""
        payload = self._bundle()

        for entry in payload["files"]:
            on_disk = (_REPO_ROOT / ".opencode" / entry["path"]).read_text(encoding="utf-8")
            with self.subTest(path=entry["path"]):
                self.assertEqual(entry["content"], on_disk)
                self.assertEqual(entry["sha256"], hashlib.sha256(entry["content"].encode("utf-8")).hexdigest())

    def test_instructions_present_non_empty_and_the_module_constant(self):
        """The ``instructions`` field must be the non-empty module constant carrying the protocol's tokens."""
        payload = self._bundle()

        self.assertEqual(payload["instructions"], INSTRUCTIONS)
        self.assertTrue(INSTRUCTIONS.strip())
        for token in (
            "customize-opencode",
            "sha256",
            "question",
            "opencode.json",
            "byte-exact",
            "agent/ste100-rewrite.md",
            "skill/ste100-rewrite/SKILL.md",
            "Add to OpenCode",
        ):
            with self.subTest(token=token):
                self.assertIn(token, INSTRUCTIONS)
        # the both-spellings collision case: a root containing both a singular and a
        # plural directory must not be guessed at
        self.assertIn("both a singular and a plural", INSTRUCTIONS)

    def test_two_calls_are_byte_identical(self):
        """The determinism pin: two generations over an unchanged tree are byte-identical."""
        first, _ = generate_bundle_text(_REPO_ROOT / ".opencode")
        second, _ = generate_bundle_text(_REPO_ROOT / ".opencode")

        self.assertEqual(first, second)

    def test_trailing_newline_and_utf8_unescaped(self):
        """The serialization must end with exactly one trailing newline."""
        text, _ = generate_bundle_text(_REPO_ROOT / ".opencode")

        self.assertTrue(text.endswith("\n"))
        self.assertFalse(text.endswith("\n\n"))

    def test_committed_bundle_is_byte_identical_to_a_fresh_generation(self):
        """The drift pin: the committed file equals the hook's regenerate step, minus the write."""
        committed = (_REPO_ROOT / _BUNDLE_RELPATH).read_text(encoding="utf-8")

        text, _ = generate_bundle_text(_REPO_ROOT / ".opencode")
        self.assertEqual(committed, text)


class TestGenerateBundleTextFixture(unittest.TestCase):
    """The generator over a tmp fixture tree (the real tree is never mutated)."""

    def setUp(self) -> None:
        self.tmp = Path(self.enterContext(tempfile.TemporaryDirectory()))  # pylint: disable=consider-using-with
        opencode = self.tmp / ".opencode"
        (opencode / "agent").mkdir(parents=True)
        (opencode / "command").mkdir(parents=True)
        (opencode / "skill" / "demo-skill").mkdir(parents=True)
        (opencode / "skill" / "other" / "nested").mkdir(parents=True)
        (opencode / "agent" / "a-agent.md").write_text("# A Agent\n", encoding="utf-8")
        (opencode / "command" / "a-command.md").write_text("# A Command\n", encoding="utf-8")
        (opencode / "skill" / "demo-skill" / "SKILL.md").write_text("# Demo Skill\n", encoding="utf-8")
        (opencode / "skill" / "other" / "nested" / "b.md").write_text("# B Nested\n", encoding="utf-8")

    def _opencode(self) -> Path:
        return self.tmp / ".opencode"

    def test_enumeration_is_complete_and_sorted_by_relative_path(self):
        """Every scoped ``*.md`` must appear, sorted by the ``.opencode/``-relative POSIX path."""
        text, count = generate_bundle_text(self._opencode())
        payload: dict[str, Any] = json.loads(text)

        paths = [entry["path"] for entry in payload["files"]]

        self.assertEqual(count, 4)
        self.assertEqual(
            paths,
            [
                "agent/a-agent.md",
                "command/a-command.md",
                "skill/demo-skill/SKILL.md",
                "skill/other/nested/b.md",
            ],
        )

    def test_a_new_scoped_file_appears_with_the_correct_sha256(self):
        """A file added to a scoped dir must appear with its verbatim content and correct sha256."""
        content = "# B Agent\n"
        (self._opencode() / "agent" / "b-agent.md").write_text(content, encoding="utf-8")

        text, count = generate_bundle_text(self._opencode())
        payload: dict[str, Any] = json.loads(text)

        self.assertEqual(count, 5)
        entry = next(e for e in payload["files"] if e["path"] == "agent/b-agent.md")
        self.assertEqual(entry["content"], content)
        self.assertEqual(entry["sha256"], hashlib.sha256(content.encode("utf-8")).hexdigest())

    def test_exclusions_never_appear(self):
        """``node_modules/``, ``package.json``/``package-lock.json``, and stray ``*.md`` are never bundled."""
        opencode = self._opencode()
        (opencode / "stray.md").write_text("# Stray\n", encoding="utf-8")
        (opencode / "zzz-skill").mkdir()
        (opencode / "zzz-skill" / "z.md").write_text("# Z\n", encoding="utf-8")
        (opencode / "node_modules" / "pkg").mkdir(parents=True)
        (opencode / "node_modules" / "pkg" / "README.md").write_text("# Pkg\n", encoding="utf-8")
        (opencode / "package.json").write_text("{}", encoding="utf-8")
        (opencode / "package-lock.json").write_text("{}", encoding="utf-8")

        text, count = generate_bundle_text(opencode)
        payload: dict[str, Any] = json.loads(text)

        self.assertEqual(count, 4)
        paths = [entry["path"] for entry in payload["files"]]
        for excluded in (
            "stray.md",
            "zzz-skill/z.md",
            "node_modules/pkg/README.md",
            "package.json",
            "package-lock.json",
        ):
            with self.subTest(excluded=excluded):
                self.assertNotIn(excluded, paths)

    def test_stray_warnings_are_bounded_one_per_top_level_entry(self):
        """One warning per stray top-level entry -- a directory yields at most one, carrying its recursive count."""
        opencode = self._opencode()
        (opencode / "stray.md").write_text("# Stray\n", encoding="utf-8")
        (opencode / "node_modules" / "pkg" / "deep").mkdir(parents=True)
        (opencode / "node_modules" / "pkg" / "README.md").write_text("# Pkg\n", encoding="utf-8")
        (opencode / "node_modules" / "pkg" / "deep" / "OTHER.md").write_text("# Other\n", encoding="utf-8")
        (opencode / "node_modules" / "README.md").write_text("# NM\n", encoding="utf-8")
        (opencode / "package.json").write_text("{}", encoding="utf-8")

        warnings = _stray_markdown_warnings(opencode)

        # exactly the three markdown strays: stray.md (top-level file), node_modules/
        # (3 files under it -> ONE warning), and nothing else; the scoped dirs and
        # the non-markdown package.json produce no warnings
        self.assertEqual(len(warnings), 2)
        node_warnings = [w for w in warnings if w.startswith(".opencode/node_modules/")]
        self.assertEqual(len(node_warnings), 1)
        self.assertIn("3 markdown file(s)", node_warnings[0])
        top_level_warnings = [w for w in warnings if w.startswith(".opencode/stray.md")]
        self.assertEqual(len(top_level_warnings), 1)
        for warning in warnings:
            for scoped in ("agent/", "command/", "skill/"):
                with self.subTest(warning=warning):
                    self.assertFalse(warning.startswith(f".opencode/{scoped}"))

    def test_absent_scoped_subdirectory_is_silently_skipped(self):
        """A scoped directory that does not exist contributes nothing -- no error, no warning."""
        shutil.rmtree(self._opencode() / "command")
        shutil.rmtree(self._opencode() / "skill")

        text, count = generate_bundle_text(self._opencode())
        payload: dict[str, Any] = json.loads(text)

        self.assertEqual(count, 1)
        self.assertEqual([entry["path"] for entry in payload["files"]], ["agent/a-agent.md"])
        self.assertEqual(_stray_markdown_warnings(self._opencode()), [])


class _HarnessBundleCommandBase(unittest.TestCase):
    """Shared setup: a tmp repo fixture (the real tree is never mutated) plus a CWD switch into it."""

    def setUp(self) -> None:
        self.tmp = Path(self.enterContext(tempfile.TemporaryDirectory()))  # pylint: disable=consider-using-with
        self._build_fixture()
        old_cwd = os.getcwd()
        os.chdir(self.tmp)
        self.addCleanup(os.chdir, old_cwd)

    def _build_fixture(self) -> None:
        """Three scoped files plus the full stray set (never bundled)."""
        opencode = self.tmp / ".opencode"
        (opencode / "agent").mkdir(parents=True)
        (opencode / "command").mkdir(parents=True)
        (opencode / "skill" / "demo-skill").mkdir(parents=True)
        (opencode / "agent" / "a-agent.md").write_text("# A Agent\n", encoding="utf-8")
        (opencode / "command" / "a-command.md").write_text("# A Command\n", encoding="utf-8")
        (opencode / "skill" / "demo-skill" / "SKILL.md").write_text("# Demo Skill\n", encoding="utf-8")
        # strays: top-level file, a similarly-named sibling directory, node_modules,
        # and the package manifest files (all never bundled; the markdown strays warn)
        (opencode / "stray.md").write_text("# Stray\n", encoding="utf-8")
        (opencode / "zzz-skill").mkdir()
        (opencode / "zzz-skill" / "z.md").write_text("# Z\n", encoding="utf-8")
        (opencode / "node_modules" / "pkg").mkdir(parents=True)
        (opencode / "node_modules" / "pkg" / "README.md").write_text("# Pkg\n", encoding="utf-8")
        (opencode / "package.json").write_text("{}", encoding="utf-8")
        (opencode / "package-lock.json").write_text("{}", encoding="utf-8")

    def _invoke(self) -> Result:
        result = runner.invoke(app, ["harness-bundle"])
        return result

    def _bundle_path(self) -> Path:
        path = self.tmp / _BUNDLE_RELPATH
        return path

    def _payload(self) -> dict[str, Any]:
        payload: dict[str, Any] = json.loads(self._bundle_path().read_text(encoding="utf-8"))
        return payload


class TestHarnessBundleCommand(_HarnessBundleCommandBase):
    """The Typer entry point end-to-end: the write path, the summary line, the exclusions."""

    def test_run_writes_the_bundle_and_prints_the_summary_line(self):
        """The command must write the bundle and print the file-count/bytes/path summary line."""
        result = self._invoke()

        self.assertEqual(result.exit_code, 0, result.output)
        self.assertTrue(self._bundle_path().is_file())
        self.assertIn("Wrote 3 harness file(s)", result.stdout)
        self.assertIn(str(self._bundle_path()), result.stdout)
        payload = self._payload()
        self.assertEqual(
            [entry["path"] for entry in payload["files"]],
            ["agent/a-agent.md", "command/a-command.md", "skill/demo-skill/SKILL.md"],
        )

    def test_first_run_creates_the_missing_output_directory(self):
        """The fixture has no ``src/`` tree at all -- the command must create it."""
        self.assertFalse((self.tmp / "src").exists())

        result = self._invoke()

        self.assertEqual(result.exit_code, 0, result.output)
        self.assertTrue(self._bundle_path().is_file())

    def test_two_runs_over_an_unchanged_tree_are_byte_identical(self):
        """End-to-end determinism: two runs over an unchanged tree produce the same bytes."""
        self._invoke()
        first = self._bundle_path().read_bytes()

        result = self._invoke()

        self.assertEqual(result.exit_code, 0, result.output)
        self.assertEqual(self._bundle_path().read_bytes(), first)

    def test_exclusions_never_appear_in_the_bundle(self):
        """The excluded paths must not appear in the written bundle."""
        result = self._invoke()

        self.assertEqual(result.exit_code, 0, result.output)
        paths = [entry["path"] for entry in self._payload()["files"]]
        for excluded in (
            "stray.md",
            "zzz-skill/z.md",
            "node_modules/pkg/README.md",
            "package.json",
            "package-lock.json",
        ):
            with self.subTest(excluded=excluded):
                self.assertNotIn(excluded, paths)

    def test_strays_warn_on_stderr(self):
        """Every stray top-level entry must warn on stderr (and never be bundled)."""
        result = self._invoke()

        self.assertEqual(result.exit_code, 0, result.output)
        for stray in ("stray.md", "zzz-skill", "node_modules"):
            with self.subTest(stray=stray):
                self.assertIn(stray, result.stderr)

    def test_symlink_escaping_opencode_is_never_bundled_and_warns(self):
        """A symlink under a scoped dir resolving outside ``.opencode/`` must not be bundled; it warns."""
        outside = self.tmp / "outside-target.md"
        outside.write_text("# Outside\n", encoding="utf-8")
        (self.tmp / ".opencode" / "agent" / "escape.md").symlink_to(outside)

        result = self._invoke()

        self.assertEqual(result.exit_code, 0, result.output)
        paths = [entry["path"] for entry in self._payload()["files"]]
        self.assertNotIn("agent/escape.md", paths)
        # the normal file in the same fixture still bundles
        self.assertIn("agent/a-agent.md", paths)
        self.assertIn("agent/escape.md", result.stderr)


class TestHarnessBundleUsageErrors(_HarnessBundleCommandBase):
    """The I/O usage errors: a missing ``.opencode/`` directory, a scoped file
    that is not decodable as UTF-8, and an unwritable/uncreatable bundle
    output path -- each exit 2, nothing written, no traceback."""

    def test_missing_opencode_dir_exits_2_and_writes_nothing(self):
        """A missing ``.opencode/`` directory: one deterministic stderr message, exit 2, nothing written."""
        shutil.rmtree(self.tmp / ".opencode")

        result = self._invoke()

        self.assertEqual(result.exit_code, 2, result.output)
        self.assertIn(".opencode", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertFalse(self._bundle_path().exists())
        self.assertFalse((self.tmp / "src").exists())

    def test_non_utf8_scoped_file_exits_2_and_writes_nothing(self):
        """A scoped file that is not decodable as UTF-8: exit 2, nothing written."""
        (self.tmp / ".opencode" / "agent" / "binary-agent.md").write_bytes(b"\xff\xfe not utf8\n")

        result = self._invoke()

        self.assertEqual(result.exit_code, 2, result.output)
        self.assertIn("nothing was written", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertFalse(self._bundle_path().exists())
        self.assertFalse((self.tmp / "src").exists())

    def test_unwritable_output_path_exits_2_and_writes_nothing(self):
        """The output directory's own path blocked as a regular file (works even as root)."""
        blocker = self.tmp / "src" / "biz" / "dfch" / "asdste100mcp" / "data"
        blocker.parent.mkdir(parents=True)
        blocker.write_text("not a directory\n", encoding="utf-8")

        result = self._invoke()

        self.assertEqual(result.exit_code, 2, result.output)
        self.assertIn("nothing was written", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertFalse(self._bundle_path().is_file())


if __name__ == "__main__":
    unittest.main()
