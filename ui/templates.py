import time
import bpy
from .elements import Group
from .manager import OverlayManager


class ViewportOverlay(Group):
    def __init__(self, title="RExport Overlay", x=50, y=None):
        super().__init__(title=title)
        self.anchor_x = x
        self.anchor_y = y
        self.start_time = time.time()
        self.timeout = None
        self.close_on_click = False

    def show(self):
        self.start_time = time.time()
        OverlayManager().add_overlay(self)

    def hide(self):
        OverlayManager().remove_overlay(self)

    def draw(self):
        region = bpy.context.region
        manager = OverlayManager()
        self.update_layout(0, 0)
        tx, ty = self.anchor_x, self.anchor_y
        mx, my = manager.mouse_pos
        if tx == 'MOUSE':
            tx = mx + 15
        elif tx == 'CENTER':
            tx = (region.width - self.width) / 2
        if ty == 'MOUSE':
            ty = my - 15
        elif ty == 'CENTER':
            ty = (region.height + self.height) / 2
        elif ty == 'BOTTOM':
            ty = self.height + 50 + getattr(self, '_stack_offset_y', 0)
        elif ty is None:
            ty = region.height - 50
        self.update_layout(tx, ty)
        super().draw()
