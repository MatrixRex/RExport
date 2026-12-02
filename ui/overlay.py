# RExport UI Overlay System (Facade)
# This file re-exports components from modular sub-scripts for backward compatibility.

__all__ = (
    "IconManager",
    "draw_texture",
    "draw_line",
    "draw_point",
    "draw_crosshair",
    "draw_text",
    "draw_icon_hud",
    "draw_icon_warning",
    "draw_rounded_rect",
    "get_rounded_rect_verts",
    "UIElement",
    "Container",
    "Column",
    "Row",
    "Group",
    "Label",
    "ProgressBar",
    "MessageBox",
    "OverlayManager",
    "REXPORT_OT_overlay_event_watcher",
    "ViewportOverlay",
    "ModalOverlay",
    "draw_info_block",
    "draw_option_set",
    "Theme",
)

from .drawing import (
    IconManager, 
    draw_texture, 
    draw_line, 
    draw_point, 
    draw_crosshair, 
    draw_text, 
    draw_icon_hud, 
    draw_icon_warning, 
    draw_rounded_rect, 
    get_rounded_rect_verts
)

from .elements import (
    UIElement, 
    Container, 
    Column, 
    Row, 
    Group, 
    Label, 
    ProgressBar, 
    MessageBox
)

from .manager import (
    OverlayManager, 
    REXPORT_OT_overlay_event_watcher
)

from .templates import (
    ViewportOverlay, 
    ModalOverlay
)

from .legacy import (
    draw_info_block, 
    draw_option_set
)

from ..core.theme import Theme