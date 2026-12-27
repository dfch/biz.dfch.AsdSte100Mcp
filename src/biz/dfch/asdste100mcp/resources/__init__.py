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

"""MCP resource registrations for the ASD-STE100 vocabulary and rules server.

Each sub-package/module registers a group of resources against the shared
``mcp`` application instance: ``rules`` for the rules resources, ``version``
for the server/library version resource, ``harness_bundle`` for the packaged
harness bundle resource.  Import this package to load all resources at once::

    from biz.dfch.asdste100mcp import resources  # noqa: F401 (side-effects only)
"""

from . import harness_bundle, rules, version  # noqa: F401

__all__ = [
    "harness_bundle",
    "rules",
    "version",
]
