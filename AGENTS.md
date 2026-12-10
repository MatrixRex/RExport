# RExport — Agent Guide

RExport is a standalone Blender add-on (Python, `bpy`, Blender 5.2+) split out of RexTools3: a batch mesh exporter with collection overrides, texture copying, GPU/CPU UV dilation, and Principled material flattening.

- **Entry**: `__init__.py` imports each module and calls its `register()` in the order listed in `modules` (no auto-discovery; the Extensions Platform review rejects `auto_load`). Add new classes to their module's `classes` tuple, and new modules to `modules`. Never call `bpy.utils.register_class` at module import time.
- **Prefixes**: operators `rexport.*` (`REXPORT_OT_*`), panels `REXPORT_PT_*`.
- **Saved RNA Properties (preserve exact names for `.blend` compatibility)**:
  - `Scene.rex_export_settings` (`RexExportSettings`)
  - `Collection.rex_export_overrides` (`RexCollectionExportOverrides`)
  - `Image["rex_texture_copy"]` (per-destination copy/dilation/max-size record)
- **Properties**: `properties.py` (`register_properties()` / `unregister_properties()`, update both).
- **Preferences**: `preferences.py` (`RExportPreferences`, `bl_idname = __package__`).
- **Messages & Theme**: `core/notify.py` (viewport overlay), `core/theme.py` (colors).
- **Monkey-patching**: `core/fbx_utils.py` patches Blender's FBX exporter; always restores originals.
- **Icons**: pick only from `.agent/allowed_icons.md`; don't guess icon names.
- **Compile check**: `py -m compileall -q .`

## Reload Blender after every task (mandatory)

RExport is installed as `bl_ext.user_default.rexport` through a junction (`%APPDATA%/Blender Foundation/Blender/5.2/extensions/user_default/rexport` → this folder). Reload after code changes:

```powershell
py .agent/scripts/reload_addon.py
```

Pass `--enable` the first time after creating the junction so Blender refreshes and enables the extension.

## Testing

Texture flatten tests run in the isolated test Blender from the RexTools repo:

```powershell
python E:\Nazmul\RexToolsBlender\.agent\scripts\blender_test.py run .agent/scripts/test_texture_flatten.py --timeout 300
python E:\Nazmul\RexToolsBlender\.agent\scripts\blender_test.py run .agent/scripts/test_texture_flatten_math.py --timeout 300
```

## Packaging

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.2\5.2\python\bin\python.exe" .github/scripts/build_extension.py
```

## Versioning

Never bump versions or write a changelog until the user confirms the work is tested in Blender. Keep `blender_manifest.toml` `version` updated using SemVer.
