# RExport

![RExport Featured Showcase](docs/promo/00_rexport_featured.png)

A standalone **Blender 5.2+** extension for one-click batch mesh exporting, per-collection overrides, and game-ready texture preparation. Your export paths, formats, and settings are saved directly inside your `.blend` file so you can reopen any project and re-export updated assets without reconfiguring anything.

## Downloads & Links

| Source | Status | Link |
| --- | --- | --- |
| **Gumroad** | Live (Free / Pay What You Want) | [Get RExport on Gumroad](https://matrixalter05.gumroad.com/l/rexport) |
| **Blender Extensions** | Pending Approval | [RExport on Blender Extensions](https://extensions.blender.org/approval-queue/rexport/) |
| **GitHub Releases** | Direct `.zip` Archives | [GitHub Releases](https://github.com/MatrixRex/RExport/releases) |
| **Feature Requests & Bugs** | GitHub Issues | [Request a Feature](https://github.com/MatrixRex/RExport/issues/new) |

- **Requirements**: Blender `5.2+`
- **License**: `GPL-3.0-or-later`

## Saved Right Inside Your `.blend` File

Set your export folders, texture copy paths, formats, saved presets, and collection overrides once — RExport stores every path and option directly inside your `.blend` file. Reopen any project weeks later and run **Batch Export** in one click without having to remember where anything goes.

## Features

### Batch Export (`FBX`, `glTF`/`GLB`, `OBJ`) & Live Preview

![RExport Batch Export Overview](docs/promo/01_rexport_overview.png)

- Export by **Objects** (per object), **Parents** (per root hierarchy), or **Collections** (per collection, with optional **Single Mesh** merging and modifier baking).
- Limit targets to **Selected**, **Visible**, or **Render Visible** objects.
- **Shared Armature**: Automatically includes a single active rig across every export target.
- **Live Export Preview**: Inspect every resolved output filename and override rule in the panel before running the export.

### Per-Collection Overrides

![RExport Per-Collection Overrides](docs/promo/02_collection_overrides.png)

- Override output folder, texture copy folder, format, export preset, origin reset, pre-rotation, pre-scale, and **Single Mesh** mode per collection in **Collection Properties → RExport Settings**.
- Child collections automatically inherit overrides from parent collections, and overrides can be cleared in one click.
- **Game-Engine Rig Helpers**: Rename exported rigs to `Armature` and optionally strip Blender's extra `Armature` container root on FBX export while keeping your bone hierarchy intact.

### Texture Copy & UV Dilation

![RExport Texture Copy and UV Dilation](docs/promo/03_texture_copy.png)

- Gather and copy all material image textures used by your exported meshes (including UDIMs and packed/unsaved images) into one folder.
- **Substance-Style UV Dilation (Padding)**: Extends UV island border pixels outward so texture seams do not bleed when mipmapped in game engines.
- **Max Size Downscale**: Cap exported texture dimensions without altering your original source images.
- **Conflict Modes**: Choose **Replace**, **Skip**, or **New Version** (`Name_v002`, ...), skipping unchanged files automatically.

### Flatten Principled PBR

![RExport Flatten Principled PBR](docs/promo/04_flatten_principled.png)

- Flatten Principled BSDF graphs into single export-ready maps (`Base Color`, `Roughness`, `Metallic`, `Alpha`, `Normal`, and HDR `.exr` `Emission`) while keeping your shader nodes editable.
- **Fast Math Mode** evaluates supported image, mix, color-ramp, bump, and math setups immediately, and automatically uses **Cycles baking** per channel when complex procedural graphs require it.

### Quick Access Everywhere

![RExport Top Bar Quick Export](docs/promo/05_topbar_quick_export.png)

- **3D Viewport → Sidebar (`N`) → RExport** (tab name configurable in Preferences).
- **3D Viewport Top Bar** quick-export button & popover dialog (toggleable in Preferences).
- **Scene Properties → RExport Global Settings** and **Collection Properties → RExport Settings**.

## Installation

1. Download the extension package from one of the official sources:
   - [RExport on Gumroad](https://matrixalter05.gumroad.com/l/rexport) (available now, `$0+`)
   - [RExport on Blender Extensions](https://extensions.blender.org/approval-queue/rexport/) *(currently in the Blender Extensions approval queue — once accepted, you will be able to install it directly inside Blender via **Get Extensions**)*
   - [GitHub Releases](https://github.com/MatrixRex/RExport/releases) (or build locally with `python .github/scripts/build_extension.py`)
2. In **Blender 5.2+**, open **Edit → Preferences → Get Extensions → Install from Disk...** and choose the downloaded `rexport-<version>.zip` file.

## Feature Requests & Support

Missing an exporter setting, engine workflow preset, or texture option? Open a request or issue on GitHub:

- [Request a Feature](https://github.com/MatrixRex/RExport/issues/new)
- [Browse Existing Issues](https://github.com/MatrixRex/RExport/issues)

## License

Licensed under **GPL-3.0-or-later**.
