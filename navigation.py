"""Fixed navigation vocabulary. No free-form keyboard or shell execution."""

ACTIONS = {
    "scroll down": ("scroll", -3),
    "scroll up": ("scroll", 3),
    "next field": ("key", "tab"),
    "previous field": ("key", "shift+tab"),
    "page down": ("key", "pagedown"),
    "page up": ("key", "pageup"),
    "go to top": ("key", "home"),
    "go to bottom": ("key", "end"),
    "move left": ("key", "left"),
    "move right": ("key", "right"),
    "move up": ("key", "up"),
    "move down": ("key", "down"),
    "press escape": ("key", "esc"),
}


def navigate(gui, phrase):
    kind, value = ACTIONS[phrase]
    if kind == "scroll":
        gui.scroll(value)
    elif value == "shift+tab":
        gui.hotkey("shift", "tab")
    else:
        gui.press(value)
