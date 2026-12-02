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

bl_info = {
    "name": "RExport",
    "author": "MatrixRex",
    "description": "Batch mesh exporter with collection overrides, texture copying, dilation, and Principled flattening",
    "blender": (5, 2, 0),
    "version": (0, 1, 0),
    "location": "View3D > Sidebar > RExport / TopBar > RExport / Scene & Collection Properties",
    "warning": "",
    "category": "Import-Export",
}

from . import auto_load, properties

auto_load.init()


def register():
    from .preferences import pre_apply_panel_categories
    pre_apply_panel_categories()
    auto_load.register()
    properties.register_properties()


def unregister():
    properties.unregister_properties()
    auto_load.unregister()
