"""The app's shared look: the button style, the scroll-bar handle and the note
field's background. The rest of the text fields' look is windowchrome's own
(README §15), applied where each is built.

Anything used by more than one module lives here, so the Settings dialog never
has to import the note dialog just for a style. Styling only one module needs
stays in that module. Imports nothing from the package except `UI_POINT_SIZE`.
"""

from __future__ import annotations

from PyQt6.QtGui import QColor, QPalette
from PyQt6.QtWidgets import QApplication
from windowchrome import BUTTON_PRIMARY, button_style

from . import UI_POINT_SIZE

# windowchrome's shared button look (README §16) at this app's text size. PRIMARY is
# the main action of a window, such as Save.
BUTTON_STYLE = button_style(point_size=UI_POINT_SIZE)
PRIMARY_BUTTON_STYLE = button_style(BUTTON_PRIMARY, point_size=UI_POINT_SIZE)

# The scroll bars' handle, pinned to the gray the GTK theme's own scroll bars
# use, so the note's bar matches the GTK apps beside it and Start Menu's. Its
# thickness is windowchrome's (README §9).
SCROLLBAR_HANDLE = "#777777"


def field_background() -> QColor:
    """The note field's background: a shade lighter than the theme's input color.

    Darker, on a dark theme, than the fill windowchrome gives a text field by
    default. That is a deliberate choice for the large note area; the Settings
    dialog's fields keep the shared fill.

    Computed from the live application palette (rather than a fixed hex) so it
    follows light and dark themes. Queried lazily — at dialog-build time, not
    import time — since no theme is attached to the palette until QApplication
    exists.
    """
    base = QApplication.palette().color(QPalette.ColorRole.Base)
    return base.lighter(130)
