import bpy
from bpy.props import (
    BoolProperty,
    EnumProperty,
    FloatProperty,
    FloatVectorProperty,
    IntProperty,
    PointerProperty,
    StringProperty,
)
from bpy.types import PropertyGroup


def get_export_presets(format_str):
    import os

    presets = [('NONE', "No Preset", "")]

    # Determine preset folder based on format
    fmt = format_str.lower()
    if fmt == 'fbx':
        folder = "export_scene.fbx"
    elif fmt == 'gltf':
        folder = "export_scene.gltf"
    elif fmt == 'obj':
        folder = "wm.obj_export"
    else:
        return presets

    paths = bpy.utils.preset_paths(os.path.join("operator", folder))
    for p in paths:
        for f in os.listdir(p):
            if f.endswith(".py"):
                name = f[:-3]
                presets.append((name, name.replace("_", " ").title(), ""))

    return presets


def get_effective_export_format(coll):
    """Recursively find the effective export format for a collection."""
    overrides = getattr(coll, "rex_export_overrides", None)
    if overrides and overrides.override_format:
        return overrides.export_format

    # Find parent
    for c in bpy.data.collections:
        if coll.name in c.children.keys():
            if c.name == "Scene Collection" or c == bpy.context.scene.collection:
                continue
            return get_effective_export_format(c)

    # Fallback to scene
    return bpy.context.scene.rex_export_settings.export_format


class RexCollectionExportOverrides(PropertyGroup):
    # Override Flags
    override_path: BoolProperty(name="Override Path", default=False)
    override_texture_copy_path: BoolProperty(name="Override Texture Copy Path", default=False)
    override_format: BoolProperty(name="Override Format", default=False)
    override_preset: BoolProperty(name="Override Preset", default=False)
    override_remove_armature_root: BoolProperty(name="Override Remove Armature Root", default=False)
    override_reset_transform: BoolProperty(name="Override Reset Transform", default=False)
    override_pre_rotation: BoolProperty(name="Override Pre Rotation", default=False)
    override_pre_scale: BoolProperty(name="Override Pre Scale", default=False)
    override_rename_armature: BoolProperty(name="Override Rename Armature", default=False)
    override_single_mesh: BoolProperty(name="Override Single Mesh", default=False)

    export_path: StringProperty(
        name="Export Path",
        description="Custom directory for this collection's export",
        default="//",
        subtype='NONE',
    )
    texture_copy_path: StringProperty(
        name="Texture Copy Path",
        description="Custom directory for copying textures",
        default="//",
        subtype='NONE',
    )
    export_format: EnumProperty(
        name="Format",
        items=[
            ('FBX', "FBX", "Export as FBX"),
            ('GLTF', "GLTF", "Export as GLTF"),
            ('OBJ', "OBJ", "Export as OBJ"),
        ],
        default='FBX',
    )

    def get_presets(self, context):
        if not context:
            return get_export_presets(self.export_format)

        coll = getattr(context, "collection", None)
        if not coll:
            return get_export_presets(self.export_format)

        fmt = get_effective_export_format(coll)
        return get_export_presets(fmt)

    export_preset: EnumProperty(
        name="Preset",
        items=get_presets,
    )
    fbx_remove_armature_root: BoolProperty(
        name="Remove Armature Root",
        description="Removes the default Armature empty root when exporting FBX",
        default=False,
    )
    reset_transform: BoolProperty(
        name="Reset Transform",
        description="Save object transforms, reset to origin (0,0,0 position/rotation), export, and restore",
        default=True,
    )
    pre_rotation: FloatVectorProperty(
        name="Pre Rotation",
        description="Rotate objects by this amount before exporting, then restore after",
        size=3,
        default=(0.0, 0.0, 0.0),
        subtype='EULER',
    )
    pre_scale: FloatProperty(
        name="Pre Scale",
        description="Scale objects by this factor before exporting, then restore after",
        default=1.0,
        min=0.001,
    )
    ui_expand_preview: BoolProperty(
        name="Expand Preview",
        default=True,
    )
    rename_armature: BoolProperty(
        name="Rename Armature to 'Armature'",
        description="Rename armature object and data to 'Armature' before export (useful for Unity root name)",
        default=False,
    )
    single_mesh: BoolProperty(
        name="Single Mesh",
        description="Merge all mesh objects under a single collection into one mesh object with non-armature modifiers applied",
        default=False,
    )


class RexExportSettings(PropertyGroup):
    texture_flatten: BoolProperty(
        name="Flatten Principled",
        description="Bake Principled BSDF inputs into export maps instead of copying their source images; "
                    "keep the editable materials unchanged",
        default=False,
    )
    texture_flatten_math: BoolProperty(
        name="Math Mode",
        description="Work out maps from image textures, colors and mix/math nodes directly, which is faster than "
                    "baking; other maps are still baked",
        default=True,
    )
    texture_flatten_resolution: EnumProperty(
        name="Resolution",
        description="Resolution of flattened maps; Source uses the largest contributing image per input, "
                    "or 1024 for procedural inputs",
        items=[
            ('SOURCE', "Source", "Use the source images' resolution"),
            ('512', "512", "512 by 512"),
            ('1024', "1K", "1024 by 1024"),
            ('2048', "2K", "2048 by 2048"),
            ('4096', "4K", "4096 by 4096"),
            ('8192', "8K", "8192 by 8192"),
        ],
        default='SOURCE',
    )
    texture_flatten_samples: IntProperty(
        name="Samples",
        description="Cycles samples for evaluating material inputs, including procedural ambient occlusion",
        default=16, min=1, max=4096,
    )
    export_path: StringProperty(
        name="Export Path",
        description="Global directory for exports",
        default="//",
        subtype='NONE',
    )
    texture_copy_path: StringProperty(
        name="Texture Copy Path",
        description="Folder where textures will be copied",
        default="//",
        subtype='NONE',
    )
    texture_dilate: BoolProperty(
        name="Dilate",
        description="Pad each copied texture like Substance Painter: every texel the export objects' UVs don't use "
                    "takes the nearest used colour, so seams don't bleed background colour in mipmaps",
        default=False,
    )
    texture_max_size: EnumProperty(
        name="Max Size",
        description="Shrink copied textures so their largest side is at most this size, keeping the aspect ratio, "
                    "file name and format. Smaller textures stay as they are, and the original images and files "
                    "are never changed",
        items=[
            ('SOURCE', "Source", "Copy textures at their original size"),
            ('512', "512", "Largest side 512"),
            ('1024', "1K", "Largest side 1024"),
            ('2048', "2K", "Largest side 2048"),
            ('4096', "4K", "Largest side 4096"),
        ],
        default='SOURCE',
    )
    texture_conflict: EnumProperty(
        name="Changed Files",
        description="What to do when the destination already has a different version of a texture",
        items=[
            ('REPLACE', "Replace", "Overwrite it with the current version"),
            ('SKIP', "Skip", "Keep the file that's there"),
            ('VERSION', "New Version", "Write the current version next to it as Name_v002, Name_v003, ..."),
        ],
        default='REPLACE',
    )
    export_mode: EnumProperty(
        name="Export Mode",
        items=[
            ('OBJECTS', "Objects", "Each object as 1 mesh"),
            ('PARENTS', "Parents", "Each top most parent as 1 mesh"),
            ('COLLECTIONS', "Collections", "Each collection as 1 mesh"),
        ],
        default='OBJECTS',
    )
    export_limit: EnumProperty(
        name="Limit",
        items=[
            ('VISIBLE', "Visible", "All scene visible objects"),
            ('SELECTED', "Selected", "Only selected objects"),
            ('RENDER', "Render Visible", "Only objects visible for render"),
        ],
        default='SELECTED',
    )
    export_format: EnumProperty(
        name="Format",
        items=[
            ('FBX', "FBX", "Export as FBX"),
            ('GLTF', "GLTF", "Export as GLTF"),
            ('OBJ', "OBJ", "Export as OBJ"),
        ],
        default='FBX',
    )
    shared_armature: BoolProperty(
        name="Shared Armature",
        description="Every export target (Object/Collection) will include the single active armature. Only works if exactly one armature is selected/visible",
        default=False,
    )

    def get_presets(self, context):
        return get_export_presets(self.export_format)

    export_preset: EnumProperty(
        name="Preset",
        items=get_presets,
    )
    last_export_path: StringProperty(
        name="Last Export Path",
        default="",
        subtype='DIR_PATH',
    )
    show_preview: BoolProperty(
        name="Show Export Preview",
        description="Show a list of unique models that will be exported",
        default=False,
    )
    ui_expand_global_preview: BoolProperty(
        name="Expand Global Preview",
        default=True,
    )
    fbx_remove_armature_root: BoolProperty(
        name="Remove Armature Root",
        description="Removes the default Armature empty root when exporting FBX",
        default=False,
    )
    reset_transform: BoolProperty(
        name="Reset Transform",
        description="Save object transforms, reset to origin (0,0,0 position/rotation), export, and restore",
        default=True,
    )
    show_additional_settings: BoolProperty(
        name="Show Additional Settings",
        description="Show additional export settings",
        default=False,
    )
    pre_rotation: FloatVectorProperty(
        name="Pre Rotation",
        description="Rotate objects by this amount before exporting, then restore after",
        size=3,
        default=(0.0, 0.0, 0.0),
        subtype='EULER',
    )
    pre_scale: FloatProperty(
        name="Pre Scale",
        description="Scale objects by this factor before exporting, then restore after",
        default=1.0,
        min=0.001,
    )
    rename_armature: BoolProperty(
        name="Rename Armature to 'Armature'",
        description="Rename armature object and data to 'Armature' before export (useful for Unity root name)",
        default=False,
    )
    single_mesh: BoolProperty(
        name="Single Mesh",
        description="Merge all mesh objects under a single collection into one mesh object with non-armature modifiers applied",
        default=False,
    )


classes = (
    RexCollectionExportOverrides,
    RexExportSettings,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    register_properties()


def unregister():
    unregister_properties()
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)


def register_properties():
    bpy.types.Scene.rex_export_settings = PointerProperty(type=RexExportSettings)
    bpy.types.Collection.rex_export_overrides = PointerProperty(type=RexCollectionExportOverrides)


def unregister_properties():
    del bpy.types.Scene.rex_export_settings
    del bpy.types.Collection.rex_export_overrides
