import importlib
import logging
import bpy
from bpy.props import BoolProperty, StringProperty

logger = logging.getLogger(__name__)

PANEL_CATEGORY_MAPPINGS = [
    ("export_panel", "REXPORT_PT_ExportManager", "category_rexport"),
]


def _redraw_areas(area_types):
    wm = getattr(bpy.context, "window_manager", None)
    if wm is None:
        return
    for window in wm.windows:
        for area in window.screen.areas:
            if area.type in area_types:
                area.tag_redraw()


def update_category_realtime(self, context):
    for module_name, class_name, pref_attr in PANEL_CATEGORY_MAPPINGS:
        try:
            module = importlib.import_module(f".panels.{module_name}", __package__)
            cls = getattr(module, class_name)
            new_cat = getattr(self, pref_attr, "RExport") or "RExport"
            if cls.bl_category != new_cat:
                try:
                    bpy.utils.unregister_class(cls)
                except Exception:
                    pass
                cls.bl_category = new_cat
                try:
                    bpy.utils.register_class(cls)
                except Exception as re_ex:
                    logger.warning("Error re-registering %s: %s", class_name, re_ex)
        except Exception as e:
            logger.warning("Error in update_category_realtime for %s: %s", class_name, e)

    _redraw_areas({'VIEW_3D'})


def update_topbar_redraw(self, context):
    _redraw_areas({'TOPBAR'})


def pre_apply_panel_categories():
    try:
        addon_name = __package__
        if not addon_name or addon_name not in bpy.context.preferences.addons:
            return
        prefs = bpy.context.preferences.addons[addon_name].preferences
        for module_name, class_name, pref_attr in PANEL_CATEGORY_MAPPINGS:
            custom_cat = getattr(prefs, pref_attr, "RExport") or "RExport"
            try:
                module = importlib.import_module(f".panels.{module_name}", __package__)
                cls = getattr(module, class_name)
                cls.bl_category = custom_cat
            except Exception as ex:
                logger.warning("Failed to pre-set category for %s: %s", class_name, ex)
    except Exception as e:
        logger.warning("Error pre-applying panel categories: %s", e)


class RExportPreferences(bpy.types.AddonPreferences):
    bl_idname = __package__

    category_rexport: StringProperty(
        name="Sidebar Tab Category",
        description="Sidebar tab category for the RExport panel",
        default="RExport",
        update=update_category_realtime,
    )
    show_topbar_button: BoolProperty(
        name="Show TopBar Button",
        description="Show the RExport button and quick-settings popover in Blender's top bar",
        default=True,
        update=update_topbar_redraw,
    )

    def draw(self, context):
        layout = self.layout
        col = layout.column()
        col.prop(self, "category_rexport")
        col.prop(self, "show_topbar_button")

        box = layout.box()
        box.label(text="Locations", icon='INFO')
        box.label(text="    1. 3D View > Sidebar > RExport")
        box.label(text="    2. TopBar header > RExport")
        box.label(text="    3. Scene Properties > RExport Global Settings")
        box.label(text="    4. Collection Properties > RExport Settings")


classes = (
    RExportPreferences,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
