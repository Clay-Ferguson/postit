"""The app's shared look: the button style and the scroll-bar handle. The text
fields' look is windowchrome's own (README §15), applied where each is built.

Anything used by more than one module lives here, so the Settings dialog never
has to import the note dialog just for a style. Styling only one module needs
stays in that module. Imports nothing from the package except `UI_POINT_SIZE`.
"""

from __future__ import annotations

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
