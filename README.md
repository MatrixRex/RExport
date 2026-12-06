# RExport

A standalone Blender 5.2+ extension for batch mesh exporting and export-ready texture preparation, split out of RexTools3.

## Features

- **Batch Export (`FBX`, `GLTF`/`GLB`, `OBJ`)**:
  - Export modes: **Objects** (per object), **Parents** (per root hierarchy), or **Collections** (per collection, with optional **Single Mesh** merging and modifier baking).
  - Scope limiters: **Selected**, **Visible**, or **Render Visible**.
  - **Shared Armature**: Automatically includes a single active armature across every export target.
  - **Per-Collection Overrides**: Override export path, texture copy path, format, preset, armature root removal, armature rename (`Armature`), reset transform, pre-rotation, pre-scale, and single-mesh mode per collection with parent-collection inheritance.
  - **FBX Armature Root Removal**: Optional FBX export patch that removes the empty `Armature` container object while keeping the bone hierarchy intact.
  - **Export Preview & Quick Controls**: Sidebar panel, TopBar quick-access button & popover, Scene Properties, and Collection Properties.
- **Copy Textures**:
  - Copies all material image textures (including UDIMs and packed/unsaved images) from export targets to a target folder.
  - **UV Dilation (Padding)**: Pads UV island borders using GPU Jump Flooding (with multi-threaded CPU fallback) to prevent mipmap seam bleeding.
  - **Max Size Downscale**: Optionally shrinks copied textures in place without altering originals.
  - **Conflict Modes**: Replace, Skip, or New Version (`Name_v002`, ...), skipping unchanged files automatically.
- **Flatten Principled**:
  - Flattens Principled BSDF graphs into single export-ready maps (`Base Color`, `Roughness`, `Metallic`, `Alpha`, `Normal`, and HDR `.exr` `Emission`).
  - **Math Mode**: Fast NumPy graph evaluation for supported image/mix/math graphs, automatically falling back to Cycles baking per channel when needed.

## Installation

**Requirements**: Blender 5.2+

1. Download the `rexport-<version>.zip` archive from the [GitHub Releases](https://github.com/MatrixRex/RExport/releases) page (or build locally with `python .github/scripts/build_extension.py`).
2. In Blender 5.2+, open **Edit → Preferences → Get Extensions → Install from Disk...** and select the `.zip` file.
