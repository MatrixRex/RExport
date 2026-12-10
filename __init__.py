# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful, but
# WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU
# General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program. If not, see <http://www.gnu.org/licenses/>.

from . import preferences, properties
from .operators import export_operators, pick_folder, select_operators
from .panels import export_panel, top_bar
from .ui import manager

# Registration order: preferences and properties first, since operators and panels read them.
modules = (
    preferences,
    properties,
    manager,
    export_operators,
    pick_folder,
    select_operators,
    export_panel,
    top_bar,
)


def register():
    preferences.pre_apply_panel_categories()
    for module in modules:
        module.register()


def unregister():
    for module in reversed(modules):
        module.unregister()
