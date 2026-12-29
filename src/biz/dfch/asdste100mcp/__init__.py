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

"""The main library init file."""

# Fallback version for the MCP initialize handshake (serverInfo.version), used only when
# the installed distribution metadata is unavailable (importlib.metadata.PackageNotFoundError).
# Mirrors `version` in pyproject.toml; keeping it in sync on release bumps is a release-process
# concern, not enforced here (see the feat-23-empty-version-response plan).
__version__: str = "3.2.0"

__all__: list[str] = []
