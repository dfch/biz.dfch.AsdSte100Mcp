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

"""Typed configuration via pydantic-settings.

All settings are read from environment variables with the ``ASDSTE100_MCP_``
prefix.  A ``.env`` file is loaded by the CLI before the server starts, so
values set there are visible here.

Environment variables
---------------------
ASDSTE100_MCP_VOCAB_FILES
    Paths to additional vocabulary files to load, separated by
    ``os.pathsep`` (``:`` on POSIX, ``;`` on Windows), or a JSON list.
    Example: ``ASDSTE100_MCP_VOCAB_FILES=/data/custom.jsonl:/data/extra.jsonl``
ASDSTE100_MCP_USE_ASDSTE100_VOCAB
    Load the built-in ASD-STE100 Issue 9 vocabulary (default: true).
ASDSTE100_MCP_USE_ASDSTE100_TECHNICAL_WORDS
    Also load the ASD-STE100 technical words vocabulary (default: false).
ASDSTE100_MCP_RULES_FILES
    Paths to additional rules files to load, separated by ``os.pathsep``,
    or a JSON list.
    Example: ``ASDSTE100_MCP_RULES_FILES=/data/custom_rules.json``
ASDSTE100_MCP_USE_ASDSTE100_RULES
    Load the built-in ASD-STE100 Issue 9 ruleset (default: true).

Singleton helpers
-----------------
Factory.create_instance(extra_files, extra_rules_files)
    Create the shared :class:`Settings` instance from the environment,
    merge *extra_files* (e.g. from the ``--file`` CLI flag) and
    *extra_rules_files* (e.g. from the ``--rules-file`` CLI flag), and
    store it. Must be called exactly once before :meth:`Factory.get_instance`.
Factory.get_instance()
    Return the shared :class:`Settings` instance.  Raises
    :exc:`AssertionError` if :meth:`Factory.create_instance` has not been
    called yet.
"""

import json
import os
import threading
from pathlib import Path
from typing import Annotated

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

# ---------------------------------------------------------------------------
# Settings model
# ---------------------------------------------------------------------------


class Settings(BaseSettings):
    """Vocab initialisation settings."""

    model_config = SettingsConfigDict(env_prefix="ASDSTE100_MCP_", extra="ignore")

    # `NoDecode`: pydantic-settings would parse a list field from the
    # environment as JSON only; `_split_path_list` parses it instead.
    vocab_files: Annotated[list[Path], NoDecode] = Field(default_factory=list)
    use_asdste100_vocab: bool = True
    use_asdste100_technical_words: bool = False
    rules_files: Annotated[list[Path], NoDecode] = Field(default_factory=list)
    use_asdste100_rules: bool = True

    @field_validator("vocab_files", "rules_files", mode="before")
    @classmethod
    def _split_path_list(cls, value: object) -> object:
        """Parse a path list given as a string (the environment).

        A string that starts with ``[`` is a JSON list. Any other string is
        split on ``os.pathsep`` (``:`` on POSIX, ``;`` on Windows); empty
        parts are ignored, so an empty string is an empty list. A value that
        is not a string (e.g. a list passed in code) is returned unchanged.
        """

        if not isinstance(value, str):
            return value
        text = value.strip()
        if text.startswith("["):
            return json.loads(text)
        return [part for part in text.split(os.pathsep) if part.strip()]


# ---------------------------------------------------------------------------
# Factory
# ---------------------------------------------------------------------------


class Factory:
    """Thread-safe singleton factory for :class:`Settings`.

    Class-level state removes the need for a module-level ``global``
    variable.  Use a double-checked lock so that concurrent first-callers
    do not race to create duplicate instances.

    Typical call sequence
    ---------------------
    1. CLI calls :meth:`create_instance` (once, before ``mcp.run()``).
    2. Server lifespan calls :meth:`get_instance` (one or more times).
    """

    _instance: Settings | None = None
    _lock: threading.Lock = threading.Lock()

    @staticmethod
    def create_instance(
        extra_files: list[Path] | None = None,
        extra_rules_files: list[Path] | None = None,
    ) -> Settings:
        """Create and store the shared :class:`Settings` instance.

        Reads configuration from environment variables, merges *extra_files*
        with any paths already set via ``ASDSTE100_MCP_VOCAB_FILES`` and
        *extra_rules_files* with any paths already set via
        ``ASDSTE100_MCP_RULES_FILES`` (duplicates removed, order preserved),
        and stores the result.

        Parameters
        ----------
        extra_files:
            Additional vocabulary file paths from the CLI ``--file`` flag.
        extra_rules_files:
            Additional rules file paths from the CLI ``--rules-file`` flag.

        Returns
        -------
        Settings
            The newly created singleton instance.

        Raises
        ------
        AssertionError
            If the singleton has already been created.
        """
        assert Factory._instance is None, (
            "Settings instance already created — create_instance() must be called only once."
        )

        with Factory._lock:
            if Factory._instance is None:
                settings = Settings()
                merged = list(dict.fromkeys(settings.vocab_files + (extra_files or [])))
                settings.vocab_files = merged
                merged_rules = list(dict.fromkeys(settings.rules_files + (extra_rules_files or [])))
                settings.rules_files = merged_rules
                Factory._instance = settings

        return Factory._instance

    @staticmethod
    def get_instance() -> Settings:
        """Return the shared :class:`Settings` instance.

        Returns
        -------
        Settings
            The singleton settings instance.

        Raises
        ------
        AssertionError
            If :meth:`create_instance` has not been called yet.
        """
        assert Factory._instance is not None, "Settings not initialised — call create_instance() before get_instance()."
        return Factory._instance
