import logging
import math
import os

import blf
import gpu
from gpu_extras.batch import batch_for_shader

logger = logging.getLogger(__name__)

# ---------- Lazy Shader Cache ----------

_shaders = {}


def _get_shader(name):
    if name not in _shaders:
        try:
            _shaders[name] = gpu.shader.from_builtin(name)
        except (ValueError, RuntimeError):
            _shaders[name] = None
    return _shaders[name]


def _get_shader_sdf():
    return _get_shader('2D_POLY_SDF')


def _get_shader_2d():
    return _get_shader('UNIFORM_COLOR')


def _get_shader_img_color():
    shader = _get_shader('IMAGE_COLOR')
    if shader is None:
        shader = _get_shader('2D_IMAGE_COLOR')
    return shader


def clear_gpu_cache():
    _shaders.clear()
    IconManager.clear()


# ---------- Asset Management ----------


class IconManager:
    _icons = {}

    @classmethod
    def clear(cls):
        cls._icons.clear()

    @classmethod
    def get_icon(cls, icon_name):
        icon_key = icon_name.lower()
        if icon_key in cls._icons:
            return cls._icons[icon_key]

        base_dir = os.path.dirname(os.path.dirname(__file__))
        path = os.path.join(base_dir, "assets", f"{icon_key}.png")

        if not os.path.exists(path):
            return None

        try:
            import OpenImageIO as oiio
            import numpy as np

            src = oiio.ImageInput.open(path)
            if not src:
                logger.warning("Failed to open icon %s", path)
                return None
            try:
                spec = src.spec()
                w, h, c = spec.width, spec.height, spec.nchannels
                pixels = src.read_image(format=oiio.FLOAT)
            finally:
                src.close()

            if pixels is None or w <= 0 or h <= 0:
                return None

            arr = np.asarray(pixels, dtype=np.float32).reshape(h, w, c)
            if c == 4:
                rgba = arr
            elif c == 3:
                rgba = np.empty((h, w, 4), dtype=np.float32)
                rgba[..., :3] = arr
                rgba[..., 3] = 1.0
            else:
                rgba = np.empty((h, w, 4), dtype=np.float32)
                rgba[..., :3] = arr[..., :1]
                rgba[..., 3] = 1.0

            rgba = np.ascontiguousarray(rgba[::-1], dtype=np.float32)
            buf = gpu.types.Buffer('FLOAT', rgba.size, rgba.ravel())
            tex = gpu.types.GPUTexture((w, h), format='RGBA8', data=buf)
            cls._icons[icon_key] = tex
            return tex
        except Exception as e:
            logger.warning("Error loading icon %s: %s", icon_key, e)
            return None


def draw_texture(texture, x, y, w, h, color=(1, 1, 1, 1)):
    """Draw a texture quad at x, y."""
    shader = _get_shader_img_color()
    if shader is None:
        return
    gpu.state.blend_set('ALPHA')
    verts = [(x, y), (x + w, y), (x + w, y - h), (x, y - h)]
    uvs = [(0, 1), (1, 1), (1, 0), (0, 0)]

    batch = batch_for_shader(shader, 'TRI_FAN', {
        "pos": verts,
        "texCoord": uvs,
    })

    shader.bind()
    shader.uniform_sampler("image", texture)
    shader.uniform_float("color", color)
    batch.draw(shader)


def draw_line(p1, p2, width=1, color=(1, 1, 1, 1)):
    shader = _get_shader_2d()
    if shader is None:
        return
    gpu.state.blend_set('ALPHA')
    batch = batch_for_shader(shader, 'LINES', {"pos": [p1, p2]})
    shader.bind()
    shader.uniform_float("color", color)
    gpu.state.line_width_set(width)
    batch.draw(shader)
    gpu.state.line_width_set(1.0)


def draw_text(text, x, y, size=14, color=(1, 1, 1, 1)):
    gpu.state.blend_set('ALPHA')
    blf.size(0, size)
    blf.color(0, *color)
    blf.position(0, x, y, 0)
    blf.draw(0, text)


def draw_icon_hud(x, y, size, color, type='INFO'):
    """Draw a stylized HUD icon based on type."""
    hh = size / 2
    tex = IconManager.get_icon(type)
    if tex:
        draw_texture(tex, x, y + hh, size, size, color)
        return

    if type in {'ERROR', 'WARNING'}:
        pts = [(x + hh, y + hh), (x, y - hh), (x + size, y - hh)]
        draw_line(pts[0], pts[1], 1.5, color)
        draw_line(pts[1], pts[2], 1.5, color)
        draw_line(pts[2], pts[0], 1.5, color)
        draw_text("!", x + hh - 3, y - 6, size=int(size * 0.75), color=color)
    elif type == 'SUCCESS':
        p1 = (x + 2, y - 2)
        p2 = (x + hh, y - hh + 2)
        p3 = (x + size - 2, y + hh - 2)
        draw_line(p1, p2, 2.5, color)
        draw_line(p2, p3, 2.5, color)
    else:
        p1 = (x + hh, y + hh)
        p2 = (x + size, y)
        p3 = (x + hh, y - hh)
        p4 = (x, y)
        draw_line(p1, p2, 1.2, color)
        draw_line(p2, p3, 1.2, color)
        draw_line(p3, p4, 1.2, color)
        draw_line(p4, p1, 1.2, color)
        draw_text("i", x + hh - 2, y - 6, size=int(size * 0.75), color=color)


def draw_rounded_rect(x, y, w, h, color_bg, color_border, radius):
    gpu.state.blend_set('ALPHA')
    shader_sdf = _get_shader_sdf()
    if shader_sdf:
        verts = [(x, y), (x + w, y), (x + w, y - h), (x, y - h)]
        batch = batch_for_shader(shader_sdf, 'TRI_FAN', {"pos": verts})
        shader_sdf.bind()
        shader_sdf.uniform_float("color", color_bg)
        shader_sdf.uniform_float("outline_color", color_border)
        shader_sdf.uniform_float("outline_thickness", 1.2)
        shader_sdf.uniform_float("radius", [radius] * 4)
        shader_sdf.uniform_float("rect", (x, y - h, w, h))
        batch.draw(shader_sdf)
        return

    shader_2d = _get_shader_2d()
    if shader_2d is None:
        return
    verts = get_rounded_rect_verts(x, y, w, h, radius)
    batch_bg = batch_for_shader(shader_2d, 'TRI_FAN', {"pos": verts})
    shader_2d.bind()
    shader_2d.uniform_float("color", color_bg)
    batch_bg.draw(shader_2d)
    if color_border[3] > 0:
        verts_border = verts + [verts[0]]
        batch_border = batch_for_shader(shader_2d, 'LINE_STRIP', {"pos": verts_border})
        shader_2d.bind()
        shader_2d.uniform_float("color", color_border)
        batch_border.draw(shader_2d)


def get_rounded_rect_verts(x, y, w, h, rounding):
    if rounding <= 0:
        return [(x, y), (x + w, y), (x + w, y - h), (x, y - h)]
    rounding = min(rounding, w / 2, h / 2)
    verts = []
    steps = 12
    for i in range(steps + 1):
        angle = math.radians(90 - (90 * i / steps))
        verts.append((x + w - rounding + math.cos(angle) * rounding, y - rounding + math.sin(angle) * rounding))
    for i in range(steps + 1):
        angle = math.radians(0 - (90 * i / steps))
        verts.append((x + w - rounding + math.cos(angle) * rounding, y - h + rounding + math.sin(angle) * rounding))
    for i in range(steps + 1):
        angle = math.radians(270 - (90 * i / steps))
        verts.append((x + rounding + math.cos(angle) * rounding, y - h + rounding + math.sin(angle) * rounding))
    for i in range(steps + 1):
        angle = math.radians(180 - (90 * i / steps))
        verts.append((x + rounding + math.cos(angle) * rounding, y - rounding + math.sin(angle) * rounding))
    return verts
