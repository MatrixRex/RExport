# Changelog

All notable changes to **RExport** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.1] - 2026-12-11

### Changed

- Modules are now imported and registered explicitly instead of being auto-discovered, as requested by the Blender Extensions review.
- Removed the `User Interface` tag; RExport is listed under `Import-Export` only.

## [1.0.0] - 2026-12-06

### Added

- Batch mesh exporter supporting `FBX`, `GLTF`/`GLB`, and `OBJ` across **Objects**, **Parents**, and **Collections** modes (including **Single Mesh** merging and **Shared Armature**).
- Hierarchical per-collection export overrides for export paths, texture copy paths, format, Blender presets (`export_scene.fbx`, `export_scene.gltf`, `wm.obj_export`), transform reset, pre-rotation, pre-scale, armature renaming, and optional FBX armature root removal.
- **Copy Textures** workflow with GPU Jump Flooding and multi-threaded CPU UV dilation (padding), optional **Max Size** downscaling, UDIM and packed/unsaved image support, and Replace / Skip / New Version conflict handling.
- **Flatten Principled** texture baking with fast NumPy **Math Mode**, automatic Cycles fallback, shared-material multi-object flattening, and HDR `.exr` emission export.
- 3D Viewport sidebar panel (with customizable tab category), TopBar quick-access export button & settings popover, and Scene/Collection Properties panels.
