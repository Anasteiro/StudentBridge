from contextlib import contextmanager
import ctypes
from dataclasses import dataclass
from functools import lru_cache
import os
import platform
import time

import cv2
import numpy as np
import pyautogui
from PIL import Image, ImageDraw, ImageFont


class _XkbState(ctypes.Structure):
    _fields_ = [
        ("group", ctypes.c_ubyte),
        ("locked_group", ctypes.c_ubyte),
        ("base_group", ctypes.c_ushort),
        ("latched_group", ctypes.c_ushort),
        ("mods", ctypes.c_ubyte),
        ("base_mods", ctypes.c_ubyte),
        ("latched_mods", ctypes.c_ubyte),
        ("locked_mods", ctypes.c_ubyte),
        ("compat_state", ctypes.c_ubyte),
        ("grab_mods", ctypes.c_ubyte),
        ("compat_grab_mods", ctypes.c_ubyte),
        ("lookup_mods", ctypes.c_ubyte),
        ("compat_lookup_mods", ctypes.c_ubyte),
        ("ptr_buttons", ctypes.c_ushort),
    ]


class _X11KeyboardLayout:
    CORE_KEYBOARD = 0x100
    DEAD_LABELS = {0xFE51: "΄", 0xFE57: "¨"}

    def __init__(self, display, keycodes):
        self.display = display
        self.keycodes = keycodes
        self.x11 = ctypes.CDLL("libX11.so.6")
        self.xkb = ctypes.CDLL("libxkbcommon.so.0")
        self.x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
        self.x11.XOpenDisplay.restype = ctypes.c_void_p
        self.x11.XCloseDisplay.argtypes = [ctypes.c_void_p]
        self.x11.XSync.argtypes = [ctypes.c_void_p, ctypes.c_int]
        self.x11.XkbGetState.argtypes = [
            ctypes.c_void_p, ctypes.c_uint, ctypes.POINTER(_XkbState)
        ]
        self.x11.XkbLockGroup.argtypes = [
            ctypes.c_void_p, ctypes.c_uint, ctypes.c_uint
        ]
        self.x11.XkbKeycodeToKeysym.argtypes = [
            ctypes.c_void_p, ctypes.c_ubyte, ctypes.c_int, ctypes.c_int
        ]
        self.x11.XkbKeycodeToKeysym.restype = ctypes.c_ulong
        self.xkb.xkb_keysym_to_utf32.argtypes = [ctypes.c_uint32]
        self.xkb.xkb_keysym_to_utf32.restype = ctypes.c_uint32
        self.connection = self.x11.XOpenDisplay(None)
        if not self.connection:
            raise RuntimeError("Could not open X11 keyboard layout connection")
        self.layouts = self._read_layouts()
        if "us" not in self.layouts or "gr" not in self.layouts:
            self.close()
            raise RuntimeError(
                "Add English (US) and Greek layouts in Ubuntu keyboard settings"
            )

    def _read_layouts(self):
        from Xlib import X

        atom = self.display.intern_atom("_XKB_RULES_NAMES")
        prop = self.display.screen().root.get_full_property(atom, X.AnyPropertyType)
        if prop is None:
            return []
        value = prop.value
        if isinstance(value, bytes):
            value = value.decode("utf-8", "replace")
        fields = value.split("\0")
        return fields[2].split(",") if len(fields) > 2 else []

    def close(self):
        if self.connection:
            self.x11.XCloseDisplay(self.connection)
            self.connection = None

    def group_for(self, language):
        layout = "gr" if language == "el" else "us"
        return self.layouts.index(layout)

    def current_group(self):
        state = _XkbState()
        if self.x11.XkbGetState(
            self.connection, self.CORE_KEYBOARD, ctypes.byref(state)
        ) != 0:
            raise RuntimeError("Could not read the active Ubuntu keyboard layout")
        return state.group

    def current_language(self):
        group = self.current_group()
        if group < len(self.layouts) and self.layouts[group] == "gr":
            return "el"
        return "en"

    def set_language(self, language):
        group = self.group_for(language)
        if not self.x11.XkbLockGroup(self.connection, self.CORE_KEYBOARD, group):
            raise RuntimeError("Ubuntu could not switch the active keyboard layout")
        self.x11.XSync(self.connection, 0)
        return language

    def key_label(self, value, language, shifted):
        keycode = self.keycodes.get(value)
        if keycode is None:
            return ""
        keysym = self.x11.XkbKeycodeToKeysym(
            self.connection, keycode, self.group_for(language), int(shifted)
        )
        if keysym in self.DEAD_LABELS:
            return self.DEAD_LABELS[keysym]
        codepoint = self.xkb.xkb_keysym_to_utf32(keysym)
        return chr(codepoint) if codepoint and chr(codepoint).isprintable() else ""

    @contextmanager
    def use_english_for_shortcut(self):
        current_group = self.current_group()
        english_group = self.group_for("en")
        if current_group != english_group:
            self.x11.XkbLockGroup(
                self.connection, self.CORE_KEYBOARD, english_group
            )
            self.x11.XSync(self.connection, 0)
        try:
            yield
        finally:
            if current_group != english_group:
                self.x11.XkbLockGroup(
                    self.connection, self.CORE_KEYBOARD, current_group
                )
                self.x11.XSync(self.connection, 0)


class _MacKeyboardLayout:
    HITOOLBOX_PATH = (
        "/System/Library/Frameworks/Carbon.framework/Frameworks/"
        "HIToolbox.framework/HIToolbox"
    )
    COREFOUNDATION_PATH = (
        "/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation"
    )
    ENGLISH_SOURCE_IDS = (
        "com.apple.keylayout.US",
        "com.apple.keylayout.ABC",
    )
    GREEK_SOURCE_ID = "com.apple.keylayout.Greek"
    GREEK_LABELS = {
        "q": ";",
        "w": "ς",
        "e": "ε",
        "r": "ρ",
        "t": "τ",
        "y": "υ",
        "u": "θ",
        "i": "ι",
        "o": "ο",
        "p": "π",
        "a": "α",
        "s": "σ",
        "d": "δ",
        "f": "φ",
        "g": "γ",
        "h": "η",
        "j": "ξ",
        "k": "κ",
        "l": "λ",
        "z": "ζ",
        "x": "χ",
        "c": "ψ",
        "v": "ω",
        "b": "β",
        "n": "ν",
        "m": "μ",
    }
    SHIFTED_LABELS = {
        "1": "!",
        "2": "@",
        "3": "#",
        "4": "$",
        "5": "%",
        "6": "^",
        "7": "&",
        "8": "*",
        "9": "(",
        "0": ")",
        "-": "_",
        "=": "+",
        "[": "{",
        "]": "}",
        "\\": "|",
        ";": ":",
        "'": '"',
        ",": "<",
        ".": ">",
        "/": "?",
        "`": "~",
    }

    def __init__(self):
        self._hitoolbox = ctypes.CDLL(self.HITOOLBOX_PATH)
        self._corefoundation = ctypes.CDLL(self.COREFOUNDATION_PATH)
        self._configure_functions()
        self._source_ids = {
            "id": ctypes.c_void_p.in_dll(
                self._hitoolbox, "kTISPropertyInputSourceID"
            ).value,
        }
        self._sources = {}
        try:
            self._load_enabled_sources()
        except (RuntimeError, ValueError):
            self.close()
            raise

    def _configure_functions(self):
        self._hitoolbox.TISCopyCurrentKeyboardInputSource.argtypes = []
        self._hitoolbox.TISCopyCurrentKeyboardInputSource.restype = ctypes.c_void_p
        self._hitoolbox.TISCreateInputSourceList.argtypes = [
            ctypes.c_void_p,
            ctypes.c_bool,
        ]
        self._hitoolbox.TISCreateInputSourceList.restype = ctypes.c_void_p
        self._hitoolbox.TISGetInputSourceProperty.argtypes = [
            ctypes.c_void_p,
            ctypes.c_void_p,
        ]
        self._hitoolbox.TISGetInputSourceProperty.restype = ctypes.c_void_p
        self._hitoolbox.TISSelectInputSource.argtypes = [ctypes.c_void_p]
        self._hitoolbox.TISSelectInputSource.restype = ctypes.c_int32

        self._corefoundation.CFArrayGetCount.argtypes = [ctypes.c_void_p]
        self._corefoundation.CFArrayGetCount.restype = ctypes.c_long
        self._corefoundation.CFArrayGetValueAtIndex.argtypes = [
            ctypes.c_void_p,
            ctypes.c_long,
        ]
        self._corefoundation.CFArrayGetValueAtIndex.restype = ctypes.c_void_p
        self._corefoundation.CFStringGetCString.argtypes = [
            ctypes.c_void_p,
            ctypes.c_char_p,
            ctypes.c_long,
            ctypes.c_uint32,
        ]
        self._corefoundation.CFStringGetCString.restype = ctypes.c_bool
        self._corefoundation.CFRetain.argtypes = [ctypes.c_void_p]
        self._corefoundation.CFRetain.restype = ctypes.c_void_p
        self._corefoundation.CFRelease.argtypes = [ctypes.c_void_p]
        self._corefoundation.CFRelease.restype = None

    def _property_string(self, source, property_key):
        value = self._hitoolbox.TISGetInputSourceProperty(
            source, property_key
        )
        if not value:
            return ""
        buffer = ctypes.create_string_buffer(256)
        if not self._corefoundation.CFStringGetCString(
            value, buffer, len(buffer), 0x08000100
        ):
            raise RuntimeError("Could not read a macOS keyboard input source.")
        return buffer.value.decode("utf-8")

    def _load_enabled_sources(self):
        sources = self._hitoolbox.TISCreateInputSourceList(None, False)
        if not sources:
            raise RuntimeError("Could not read enabled macOS keyboard layouts.")

        found = {}
        try:
            source_count = self._corefoundation.CFArrayGetCount(sources)
            for index in range(source_count):
                source = self._corefoundation.CFArrayGetValueAtIndex(
                    sources, index
                )
                source_id = self._property_string(
                    source, self._source_ids["id"]
                )
                if source_id in self.ENGLISH_SOURCE_IDS:
                    language = "en"
                    priority = self.ENGLISH_SOURCE_IDS.index(source_id)
                elif source_id == self.GREEK_SOURCE_ID:
                    language = "el"
                    priority = 0
                else:
                    continue

                current = found.get(language)
                if current is None or priority < current[0]:
                    if current is not None:
                        self._corefoundation.CFRelease(current[1])
                    retained_source = self._corefoundation.CFRetain(source)
                    found[language] = (priority, retained_source)
        finally:
            self._corefoundation.CFRelease(sources)

        self._sources = {
            language: source for language, (_, source) in found.items()
        }

    def current_language(self):
        source = self._hitoolbox.TISCopyCurrentKeyboardInputSource()
        if not source:
            raise RuntimeError("Could not read the active macOS keyboard layout.")
        try:
            source_id = self._property_string(
                source, self._source_ids["id"]
            )
        finally:
            self._corefoundation.CFRelease(source)

        return "el" if source_id == self.GREEK_SOURCE_ID else "en"

    def set_language(self, language):
        source = self._sources.get(language)
        if source is None:
            raise RuntimeError(
                "Enable both English and Greek under System Settings > "
                "Keyboard > Text Input."
            )
        status = self._hitoolbox.TISSelectInputSource(source)
        if status != 0:
            raise RuntimeError(
                f"macOS could not switch to the {language.upper()} keyboard "
                f"layout (error {status})."
            )
        return language

    def key_label(self, value, language, shifted):
        label = self.GREEK_LABELS.get(value, value) if language == "el" else value
        if not shifted:
            return label
        if label.isalpha():
            return label.upper()
        return self.SHIFTED_LABELS.get(value, value)

    @contextmanager
    def use_english_for_shortcut(self):
        current = self.current_language()
        if current != "en":
            self.set_language("en")
        try:
            yield
        finally:
            if current != "en":
                self.set_language(current)

    def close(self):
        for source in self._sources.values():
            self._corefoundation.CFRelease(source)
        self._sources.clear()


class _WindowsKeyboardLayout:
    KLIDS = {"en": "00000409", "el": "00000408"}
    LANGUAGE_IDS = {"en": 0x0409, "el": 0x0408}
    WM_INPUTLANGCHANGEREQUEST = 0x0050
    KLF_NOTELLSHELL = 0x0080
    SMTO_ABORTIFHUNG = 0x0002
    GREEK_LABELS = _MacKeyboardLayout.GREEK_LABELS
    SHIFTED_LABELS = _MacKeyboardLayout.SHIFTED_LABELS

    def __init__(self, user32=None):
        self._user32 = user32 or ctypes.WinDLL("user32", use_last_error=True)
        self._user32.GetForegroundWindow.restype = ctypes.c_void_p
        self._user32.GetWindowThreadProcessId.argtypes = [
            ctypes.c_void_p,
            ctypes.c_void_p,
        ]
        self._user32.GetWindowThreadProcessId.restype = ctypes.c_ulong
        self._user32.GetKeyboardLayout.argtypes = [ctypes.c_ulong]
        self._user32.GetKeyboardLayout.restype = ctypes.c_void_p
        self._user32.LoadKeyboardLayoutW.argtypes = [
            ctypes.c_wchar_p,
            ctypes.c_uint,
        ]
        self._user32.LoadKeyboardLayoutW.restype = ctypes.c_void_p
        self._user32.SendMessageTimeoutW.argtypes = [
            ctypes.c_void_p,
            ctypes.c_uint,
            ctypes.c_size_t,
            ctypes.c_void_p,
            ctypes.c_uint,
            ctypes.c_uint,
            ctypes.POINTER(ctypes.c_size_t),
        ]
        self._user32.SendMessageTimeoutW.restype = ctypes.c_size_t

        self._layouts = {}
        for language, klid in self.KLIDS.items():
            layout = self._user32.LoadKeyboardLayoutW(
                klid, self.KLF_NOTELLSHELL
            )
            if (
                not layout
                or int(layout) & 0xFFFF != self.LANGUAGE_IDS[language]
            ):
                raise RuntimeError(
                    "Enable English (US) and Greek in Windows Settings > "
                    "Time & language > Language & region"
                )
            self._layouts[language] = int(layout)

    def _foreground_window(self):
        window = self._user32.GetForegroundWindow()
        if not window:
            raise RuntimeError("Could not identify the active application window")
        thread_id = self._user32.GetWindowThreadProcessId(window, None)
        if not thread_id:
            raise RuntimeError("Could not identify the active window thread")
        return window, thread_id

    def current_language(self):
        _, thread_id = self._foreground_window()
        layout = self._user32.GetKeyboardLayout(thread_id)
        if not layout:
            raise RuntimeError("Could not read the active Windows keyboard layout")
        language_id = int(layout) & 0xFFFF
        for language, expected_id in self.LANGUAGE_IDS.items():
            if language_id == expected_id:
                return language
        raise RuntimeError(
            "The active application must use an English (US) or Greek "
            "keyboard layout"
        )

    def set_language(self, language):
        layout = self._layouts.get(language)
        if layout is None:
            raise RuntimeError(f"Unsupported Windows keyboard language: {language}")
        window, _ = self._foreground_window()
        result = ctypes.c_size_t()
        accepted = self._user32.SendMessageTimeoutW(
            window,
            self.WM_INPUTLANGCHANGEREQUEST,
            0,
            ctypes.c_void_p(layout),
            self.SMTO_ABORTIFHUNG,
            1000,
            ctypes.byref(result),
        )
        if not accepted:
            raise RuntimeError(
                f"Windows did not accept the {language.upper()} keyboard layout"
            )
        if self.current_language() != language:
            raise RuntimeError(
                f"The active application did not switch to the "
                f"{language.upper()} keyboard layout"
            )
        return language

    def key_label(self, value, language, shifted):
        label = self.GREEK_LABELS.get(value, value) if language == "el" else value
        if not shifted:
            return label
        if label.isalpha():
            return label.upper()
        return self.SHIFTED_LABELS.get(value, value)

    @contextmanager
    def use_english_for_shortcut(self):
        current = self.current_language()
        if current != "en":
            self.set_language("en")
        try:
            yield
        finally:
            if current != "en":
                self.set_language(current)

    def close(self):
        pass


@dataclass(frozen=True)
class Key:
    label: str
    action: str
    value: str = ""
    shifted_value: str = ""
    weight: float = 1.0


def _character(value, shifted_value=None, weight=1.0):
    if shifted_value is None:
        shifted_value = value.upper() if value.isalpha() else value
    return Key(value, "character", value, shifted_value, weight)


KEY_ROWS = (
    (
        _character("`", "~"),
        _character("1", "!"), _character("2", "@"),
        _character("3", "#"), _character("4", "$"),
        _character("5", "%"), _character("6", "^"),
        _character("7", "&"), _character("8", "*"),
        _character("9", "("), _character("0", ")"),
        _character("-", "_"), _character("=", "+"),
        Key("Backspace", "backspace", weight=1.8),
    ),
    (
        *(_character(letter) for letter in "qwertyuiop"),
        _character("[", "{"), _character("]", "}"),
        _character("\\", "|"),
    ),
    (
        Key("Caps Lock", "caps_lock", weight=1.6),
        *(_character(letter) for letter in "asdfghjkl"),
        _character(";", ":"), _character("'", '"'),
        Key("Enter", "enter", weight=1.6),
    ),
    (
        Key("Shift", "shift", weight=1.7),
        *(_character(letter) for letter in "zxcvbnm"),
        _character(",", "<"), _character(".", ">"),
        _character("/", "?"),
        Key("Delete", "delete", weight=1.7),
    ),
    (
        Key("Ctrl", "ctrl", weight=1.2),
        Key("Space", "space", weight=5.0),
        Key("EN/EL", "language", weight=1.2),
        Key("Minimize", "toggle", "hide", weight=1.8),
    ),
)

SHOW_KEY = Key("Show Keyboard", "toggle", "show")
MODE_KEYS = (
    Key("Face", "mode", "face"),
    Key("Gestures", "mode", "keyboard"),
)
NAVIGATION_ROWS = (MODE_KEYS,) + KEY_ROWS


class VirtualKeyboard:
    WINDOW_NAME = "FacePilot Keyboard"
    SIZE_SCALE = 0.6
    WINDOW_OPACITY = 0.82
    BACKGROUND = (24, 28, 36)
    KEY_COLOR = (47, 54, 66)
    KEY_BORDER = (77, 89, 105)
    ACCENT_COLOR = (211, 202, 107)
    TEXT_COLOR = (238, 242, 247)
    MUTED_COLOR = (147, 160, 176)
    HOVER_COLOR = (48, 112, 145)
    ACTIVE_COLOR = (44, 142, 108)
    SELECTED_COLOR = (0, 170, 255)
    BACKSPACE_REPEAT_DELAY = 0.18
    BACKSPACE_REPEAT_INTERVAL = 0.09
    BACKSPACE_REPEAT_MIN_INTERVAL = 0.035
    BACKSPACE_REPEAT_ACCELERATION = 0.20
    BACKSPACE_WINK_OPEN_THRESHOLD = 0.3
    BACKSPACE_WINK_HOLD_THRESHOLD = 0.4
    BACKSPACE_OTHER_EYE_HOLD_THRESHOLD = 0.45
    BACKSPACE_OTHER_EYE_CLOSED_THRESHOLD = 0.55

    def __init__(self):
        screen_width, screen_height = pyautogui.size()
        self.width = max(
            int(240 * self.SIZE_SCALE),
            min(
                int(1180 * self.SIZE_SCALE),
                int(screen_width * 0.75 * self.SIZE_SCALE)
            )
        )
        self.full_height = min(
            int(430 * self.SIZE_SCALE),
            max(
                int(280 * self.SIZE_SCALE),
                int(screen_height * 0.40),
            ),
        )
        self.minimized_height = round(68 * self.SIZE_SCALE)
        self._base_dimensions = (
            self.width,
            self.full_height,
            self.minimized_height,
        )
        self._accessibility_font_scale = 1.0
        self.HOVER_TEXT_COLOR = self.TEXT_COLOR
        self.SELECTED_TEXT_COLOR = self.TEXT_COLOR
        self.ACTIVE_TEXT_COLOR = self.TEXT_COLOR
        self.x = max(0, (screen_width - self.width) // 2)
        self.screen_height = screen_height

        self.visible = False
        self.minimized = False
        self.input_allowed = True
        self.language = "en"
        self.mode = "face"
        self.caps_lock = False
        self.shift_active = False
        self.ctrl_active = False
        self.pointer_over_window = False
        self.hovered_key = None
        self.selected_key = KEY_ROWS[2][1]
        self._hit_regions = []
        self._key_centers = {}
        self._grid_keys = {key for row in NAVIGATION_ROWS for key in row}
        self._last_activated = None
        self._last_activated_at = 0.0
        self._backspace_source = None
        self._backspace_started = 0.0
        self._backspace_next = 0.0
        self._backspace_modifiers = (False, False)
        self._backspace_wait_for_open_eyes = False
        self._opened = False
        self._needs_reposition = True
        self._x11_display = None
        self._x11_root = None
        self._keyboard_layout = None
        self._x11_window = None
        self._x11_mouse_overlay = None
        self._x11_mouse_overlay_geometry = None
        self._x11_mouse_overlay_mapped = False
        self._x11_mouse_overlay_last_raise = 0.0
        self._main_toggle_rect = None
        self._main_frame_size = None
        self._qt_overlay_managed = False
        self._qt_show_overlay = None
        self._qt_render_overlay = None
        self._qt_overlay_geometry = None

    def attach_qt_overlay(self, show_overlay, render_overlay, geometry=None):
        """Use a Qt-owned overlay instead of a platform-specific native window."""
        self._qt_overlay_managed = True
        self._qt_show_overlay = show_overlay
        self._qt_render_overlay = render_overlay
        self._qt_overlay_geometry = geometry

    def update_qt_overlay_geometry(self, x, y, width, height):
        self._qt_overlay_geometry = (x, y, width, height)

    def set_accessibility_preferences(self, preferences, palette):
        scale = 1.2 if preferences["increase_controls"] else 1.0
        self.width = round(self._base_dimensions[0] * scale)
        self.full_height = round(self._base_dimensions[1] * scale)
        self.minimized_height = round(self._base_dimensions[2] * scale)
        self.x = max(0, (pyautogui.size()[0] - self.width) // 2)
        self._accessibility_font_scale = preferences["font_size"] / 13
        self.BACKGROUND = self._hex_to_bgr(palette["background"])
        self.KEY_COLOR = self._hex_to_bgr(palette["control"])
        self.KEY_BORDER = self._hex_to_bgr(palette["border"])
        self.ACCENT_COLOR = self._hex_to_bgr(palette["accent"])
        self.TEXT_COLOR = self._hex_to_bgr(palette["foreground"])
        self.MUTED_COLOR = self._hex_to_bgr(
            palette.get("keyboard_muted", palette["muted"])
        )
        self.HOVER_COLOR = self._hex_to_bgr(
            palette.get("keyboard_hover", palette["accent"])
        )
        self.SELECTED_COLOR = self._hex_to_bgr(
            palette.get("keyboard_selected", palette["accent"])
        )
        self.ACTIVE_COLOR = self._hex_to_bgr(
            palette.get("keyboard_active", palette["active"])
        )
        self.HOVER_TEXT_COLOR = self._hex_to_bgr(
            palette.get("keyboard_hover_foreground", palette["foreground"])
        )
        self.SELECTED_TEXT_COLOR = self._hex_to_bgr(
            palette.get("keyboard_selected_foreground", palette["foreground"])
        )
        self.ACTIVE_TEXT_COLOR = self._hex_to_bgr(
            palette.get("keyboard_active_foreground", palette["foreground"])
        )
        self._needs_reposition = True

    @staticmethod
    def _hex_to_bgr(value):
        return tuple(
            int(value[index:index + 2], 16)
            for index in (5, 3, 1)
        )

    def open(self):
        system = platform.system()
        if system == "Darwin":
            self._open_macos_keyboard_layout()
        elif system == "Windows":
            self._open_windows_keyboard_layout()

        if self._qt_overlay_managed:
            self._opened = True
            if system == "Linux":
                self._open_qt_keyboard_layout()
            self._set_native_visibility(False)
            return

        x11_display = None
        previous_focus = None
        if system == "Linux":
            if (
                os.environ.get("XDG_SESSION_TYPE", "").lower() == "wayland"
                or os.environ.get("WAYLAND_DISPLAY")
            ):
                raise RuntimeError(
                    "The non-focusable virtual keyboard requires Linux X11; "
                    "Wayland is not supported."
                )

            from Xlib import display

            x11_display = display.Display()
            previous_focus = x11_display.get_input_focus().focus

        try:
            cv2.namedWindow(self.WINDOW_NAME, cv2.WINDOW_AUTOSIZE)
            cv2.setMouseCallback(self.WINDOW_NAME, self._on_keyboard_mouse)
            self._opened = True
            cv2.imshow(self.WINDOW_NAME, self._render())
            height = self.minimized_height if self.minimized else self.full_height
            y = max(0, self.screen_height - height - 48)
            cv2.moveWindow(self.WINDOW_NAME, self.x, y)
            self._needs_reposition = False

            if x11_display is not None:
                cv2.waitKey(1)
                self._configure_x11_window(x11_display, previous_focus)
                self._x11_display = x11_display
                self._x11_root = x11_display.screen().root
                try:
                    self._keyboard_layout = _X11KeyboardLayout(
                        x11_display, pyautogui._pyautogui_x11.keyboardMapping
                    )
                    self.language = self._keyboard_layout.current_language()
                except (AttributeError, OSError, RuntimeError, ValueError) as error:
                    print(f"[WARNING] EN/EL switching unavailable: {error}")
                x11_display = None
            else:
                self._set_topmost()

            self._set_native_visibility(False)
        finally:
            if x11_display is not None:
                x11_display.close()

    def _open_qt_keyboard_layout(self):
        x11_display = None
        try:
            from Xlib import display

            x11_display = display.Display()
            self._keyboard_layout = _X11KeyboardLayout(
                x11_display, pyautogui._pyautogui_x11.keyboardMapping
            )
            self.language = self._keyboard_layout.current_language()
        except (AttributeError, ImportError, OSError, RuntimeError) as error:
            print(f"[WARNING] EN/EL switching unavailable: {error}")
        finally:
            if x11_display is not None:
                x11_display.close()

    def _open_macos_keyboard_layout(self):
        try:
            self._keyboard_layout = _MacKeyboardLayout()
            self.language = self._keyboard_layout.current_language()
        except (AttributeError, OSError, RuntimeError) as error:
            self._keyboard_layout = None
            print(f"[WARNING] EN/EL switching unavailable: {error}")

    def _open_windows_keyboard_layout(self):
        try:
            self._keyboard_layout = _WindowsKeyboardLayout()
            self.language = self._keyboard_layout.current_language()
        except (AttributeError, OSError, RuntimeError) as error:
            self._keyboard_layout = None
            print(f"[WARNING] EN/EL switching unavailable: {error}")

    def close(self):
        self._stop_backspace_hold()
        if self._qt_overlay_managed:
            self.visible = False
            self._set_native_visibility(False)
            self._opened = False
            if self._keyboard_layout is not None:
                self._keyboard_layout.close()
                self._keyboard_layout = None
            return

        try:
            if self._x11_mouse_overlay is not None:
                self._x11_mouse_overlay.destroy()
                self._x11_mouse_overlay = None
                self._x11_mouse_overlay_mapped = False
        finally:
            if self._opened:
                cv2.destroyWindow(self.WINDOW_NAME)
                self._opened = False
            if self._keyboard_layout is not None:
                self._keyboard_layout.close()
                self._keyboard_layout = None
            if self._x11_display is not None:
                self._x11_display.close()
                self._x11_display = None
                self._x11_root = None
                self._x11_window = None

    def show(self):
        if not self._opened or not self.visible:
            return

        frame = self._render()
        if self._qt_overlay_managed:
            if self._qt_render_overlay is not None:
                self._qt_render_overlay(frame)
            self._update_pointer_state()
            return

        cv2.imshow(self.WINDOW_NAME, frame)

        if self._needs_reposition:
            height = self.minimized_height if self.minimized else self.full_height
            y = max(0, self.screen_height - height - 48)
            cv2.moveWindow(self.WINDOW_NAME, self.x, y)
            self._needs_reposition = False

        self._update_pointer_state()
        self._update_x11_mouse_overlay()

    def toggle_visibility(self):
        return self.set_visible(not self.visible)

    def set_visible(self, visible):
        if self.visible == visible:
            return "Keyboard shown" if visible else "Keyboard hidden"

        if not visible:
            self._stop_backspace_hold()
            self.visible = False
            self.pointer_over_window = False
            self.hovered_key = None
            self._set_x11_mouse_overlay_visible(False)
            self._set_native_visibility(False)
            return "Keyboard hidden"

        self.visible = True
        self.mode = "keyboard"
        self._needs_reposition = True
        self._set_native_visibility(True)
        self.show()
        return "Keyboard shown"

    def draw_main_toggle(self, frame):
        frame_height, frame_width = frame.shape[:2]
        self._main_frame_size = (frame_width, frame_height)
        button_width = min(220, frame_width - 24)
        self._main_toggle_rect = (
            frame_width - button_width - 12,
            12,
            frame_width - 12,
            50
        )
        left, top, right, bottom = self._main_toggle_rect
        fill = self.ACTIVE_COLOR if self.visible else self.KEY_COLOR
        cv2.rectangle(frame, (left, top), (right, bottom), fill, -1)
        cv2.rectangle(
            frame,
            (left, top),
            (right, bottom),
            self.KEY_BORDER,
            1
        )
        label = "Hide Keyboard" if self.visible else "Show Keyboard"
        size = cv2.getTextSize(
            label, cv2.FONT_HERSHEY_SIMPLEX, 0.48, 1
        )[0]
        text_x = left + (right - left - size[0]) // 2
        text_y = top + (bottom - top + size[1]) // 2
        cv2.putText(
            frame,
            label,
            (text_x, text_y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.48,
            self.TEXT_COLOR,
            1,
            cv2.LINE_AA
        )

    def handle_main_mouse(self, event, x, y, flags, parameter):
        if (
            event == cv2.EVENT_LBUTTONDOWN
            and self._main_toggle_rect is not None
            and self._point_in_rect(x, y, self._main_toggle_rect)
        ):
            print(f"[KEYBOARD] {self.toggle_visibility()}")

    def toggle_from_face_pointer(self):
        if self._main_toggle_rect is None:
            return None

        window_x, window_y, window_width, window_height = cv2.getWindowImageRect(
            "FacePilot"
        )
        if window_width <= 0 or window_height <= 0 or self._main_frame_size is None:
            return None

        position = pyautogui.position()
        frame_width, frame_height = self._main_frame_size
        x = int((position.x - window_x) * frame_width / window_width)
        y = int((position.y - window_y) * frame_height / window_height)
        if self._point_in_rect(x, y, self._main_toggle_rect):
            return self.toggle_visibility()
        return None

    def activate_hovered_key(self, hold_source=None):
        self._update_pointer_state()

        if not self.visible or not self.pointer_over_window:
            return None

        if self.hovered_key is None:
            return "Keyboard: move cursor onto a key"

        return self._activate_key(self.hovered_key, hold_source)

    def activate_selected_key(self, hold_source=None):
        if self.visible and not self.minimized and self.mode == "keyboard":
            return self._activate_key(self.selected_key, hold_source)
        return None

    def _activate_key(self, key, hold_source=None):
        if not self.visible:
            return None
        if (
            not self.input_allowed
            and key.action in ("character", "backspace", "delete", "enter", "space")
        ):
            return "Enable macOS Accessibility access to type"
        if self._keyboard_layout is not None:
            try:
                self.language = self._keyboard_layout.current_language()
            except RuntimeError as error:
                return f"Could not read keyboard layout: {error}"

        if (
            key.action == "backspace"
            and hold_source != "mouse"
            and self._backspace_wait_for_open_eyes
        ):
            return "Keyboard: open eyes to resume Backspace"

        if (
            key.action == "backspace"
            and hold_source in ("LEFT_WINK", "RIGHT_WINK")
            and hold_source == self._backspace_source
        ):
            return "Holding Backspace"

        self._stop_backspace_hold()
        if key in self._grid_keys:
            self.selected_key = key
        self._last_activated = key
        self._last_activated_at = time.monotonic()

        if key.action == "toggle":
            if key.value == "hide":
                self.minimized = True
            else:
                self.minimized = False
            self.pointer_over_window = False
            self.hovered_key = None
            self._needs_reposition = True
            return "Keyboard minimized" if self.minimized else "Keyboard shown"

        if key.action == "mode":
            return self.set_mode(key.value)

        if key.action == "language":
            if self._keyboard_layout is None:
                if platform.system() == "Darwin":
                    return (
                        "Enable English and Greek in System Settings > "
                        "Keyboard > Text Input"
                    )
                if platform.system() == "Windows":
                    return (
                        "Enable English (US) and Greek in Windows Settings > "
                        "Time & language > Language & region"
                    )
                return "Language switching requires Ubuntu X11 with English and Greek layouts"
            target = "el" if self.language == "en" else "en"
            try:
                self.language = self._keyboard_layout.set_language(target)
            except RuntimeError as error:
                return f"Language switch failed: {error}"
            return f"Language: {'EL' if self.language == 'el' else 'EN'}"

        if key.action == "character":
            character = self._character_to_type(key)
            if self.ctrl_active:
                modifiers = ["ctrl"]
                if self.shift_active:
                    modifiers.append("shift")
                try:
                    if self._keyboard_layout is None:
                        pyautogui.hotkey(*modifiers, key.value)
                    else:
                        with self._keyboard_layout.use_english_for_shortcut():
                            pyautogui.hotkey(*modifiers, key.value)
                except RuntimeError as error:
                    self.ctrl_active = False
                    self.shift_active = False
                    return f"Keyboard shortcut failed: {error}"
                result = f"Pressed {'+'.join(modifiers).upper()}+{key.value.upper()}"
            else:
                shifted = self._character_shifted(key)
                pyautogui.write(key.shifted_value if shifted else key.value)
                result = f"Typed {character}"
            self.ctrl_active = False
            self.shift_active = False
            return result

        if key.action in ("backspace", "delete", "enter", "space"):
            modifiers = (self.ctrl_active, self.shift_active)
            self._press_special(key.action, modifiers)
            self.ctrl_active = False
            self.shift_active = False
            if key.action == "backspace" and hold_source is not None:
                self._backspace_source = hold_source
                self._backspace_modifiers = modifiers
                self._backspace_started = time.monotonic()
                self._backspace_next = (
                    self._backspace_started + self.BACKSPACE_REPEAT_DELAY
                )
            return f"Pressed {key.label}"

        if key.action == "shift":
            self.shift_active = not self.shift_active
            return "Shift on" if self.shift_active else "Shift off"

        if key.action == "ctrl":
            self.ctrl_active = not self.ctrl_active
            return "Ctrl on" if self.ctrl_active else "Ctrl off"

        if key.action == "caps_lock":
            self.caps_lock = not self.caps_lock
            return "Caps Lock on" if self.caps_lock else "Caps Lock off"

        return None

    @staticmethod
    def _press_special(action, modifiers):
        ctrl, shift = modifiers
        keys = (["ctrl"] if ctrl else []) + (["shift"] if shift else [])
        if keys:
            pyautogui.hotkey(*keys, action)
        else:
            pyautogui.press(action)

    def _stop_backspace_hold(self):
        self._backspace_source = None

    @property
    def is_wink_backspace_held(self):
        return self._backspace_source in ("LEFT_WINK", "RIGHT_WINK")

    def update_backspace_hold(
        self, eye_state, face_detected=True, left_eye=None, right_eye=None
    ):
        if not self.input_allowed:
            self._stop_backspace_hold()
            return
        if left_eye is not None and right_eye is not None:
            eyes_open = (
                left_eye < self.BACKSPACE_WINK_OPEN_THRESHOLD
                and right_eye < self.BACKSPACE_WINK_OPEN_THRESHOLD
            )
        else:
            eyes_open = eye_state == "OPEN"
        if face_detected and eyes_open:
            self._backspace_wait_for_open_eyes = False

        source = self._backspace_source
        if source is None:
            return

        if not self.visible or self.minimized:
            self._stop_backspace_hold()
            return

        if source != "mouse":
            if not face_detected:
                self._backspace_wait_for_open_eyes = True
                self._stop_backspace_hold()
                return
            if self.mode not in ("face", "keyboard"):
                self._stop_backspace_hold()
                return
            if self.mode == "face":
                self._update_pointer_state()
                key = self.hovered_key
            else:
                key = self.selected_key
            if key is None or key.action != "backspace":
                self._stop_backspace_hold()
                return

            if left_eye is not None and right_eye is not None:
                wink_eye, other_eye = (
                    (left_eye, right_eye)
                    if source == "LEFT_WINK" else (right_eye, left_eye)
                )
                if (
                    wink_eye < self.BACKSPACE_WINK_OPEN_THRESHOLD
                    or other_eye >= self.BACKSPACE_OTHER_EYE_CLOSED_THRESHOLD
                ):
                    self._stop_backspace_hold()
                    return
                if (
                    wink_eye < self.BACKSPACE_WINK_HOLD_THRESHOLD
                    or other_eye >= self.BACKSPACE_OTHER_EYE_HOLD_THRESHOLD
                ):
                    return
            elif eye_state != source:
                self._stop_backspace_hold()
                return

        now = time.monotonic()
        if now >= self._backspace_next:
            self._press_special("backspace", self._backspace_modifiers)
            held_time = now - self._backspace_started
            interval = max(
                self.BACKSPACE_REPEAT_MIN_INTERVAL,
                self.BACKSPACE_REPEAT_INTERVAL
                - self.BACKSPACE_REPEAT_ACCELERATION
                * (held_time - self.BACKSPACE_REPEAT_DELAY)
            )
            self._backspace_next = now + interval

    def _on_keyboard_mouse(self, event, x, y, flags, parameter):
        if event == cv2.EVENT_LBUTTONUP and self._backspace_source == "mouse":
            self._stop_backspace_hold()
        if not self.visible:
            return

        if event == cv2.EVENT_MOUSEMOVE:
            self.pointer_over_window = True
            self.hovered_key = self._hit_test(x, y)
            if (
                self._backspace_source == "mouse"
                and (self.hovered_key is None or self.hovered_key.action != "backspace")
            ):
                self._stop_backspace_hold()
        elif event == cv2.EVENT_LBUTTONDOWN:
            key = self._hit_test(x, y)
            if key is not None:
                self.pointer_over_window = True
                self.hovered_key = key
                print(f"[KEYBOARD] {self._activate_key(key, 'mouse')}")

    def _character_shifted(self, key):
        is_letter = key.value.isalpha()
        if self._keyboard_layout is not None:
            label = self._keyboard_layout.key_label(key.value, self.language, False)
            if label:
                is_letter = label.isalpha()
        return self.caps_lock != self.shift_active if is_letter else self.shift_active

    def _character_to_type(self, key, shifted=None):
        if shifted is None:
            shifted = self._character_shifted(key)
        if self._keyboard_layout is not None:
            label = self._keyboard_layout.key_label(
                key.value, self.language, shifted
            )
            if label:
                return label
        return key.shifted_value if shifted else key.value

    def set_mode(self, mode):
        if mode not in ("mouse", "face", "keyboard"):
            raise ValueError(f"Unknown virtual keyboard mode: {mode}")
        if mode != self.mode:
            self._stop_backspace_hold()
        self.mode = mode
        return f"Mode: {mode}"

    def poll_x11_events(self):
        if self._x11_display is None:
            return

        from Xlib import X

        while self._x11_display.pending_events():
            event = self._x11_display.next_event()
            if (
                self.visible
                and self._x11_mouse_overlay is not None
                and event.type == X.MotionNotify
            ):
                x, y = self._x11_pointer_coordinates(event)
                self._on_keyboard_mouse(
                    cv2.EVENT_MOUSEMOVE,
                    x,
                    y,
                    0,
                    None
                )
            elif self.visible and event.type == X.ButtonPress:
                mouse_events = {
                    1: cv2.EVENT_LBUTTONDOWN,
                    2: cv2.EVENT_MBUTTONDOWN,
                    3: cv2.EVENT_RBUTTONDOWN
                }
                mouse_event = mouse_events.get(event.detail)
                if mouse_event is not None:
                    x, y = self._x11_pointer_coordinates(event)
                    self._on_keyboard_mouse(
                        mouse_event,
                        x,
                        y,
                        0,
                        None
                    )
            elif self.visible and event.type == X.ButtonRelease and event.detail == 1:
                self._on_keyboard_mouse(cv2.EVENT_LBUTTONUP, 0, 0, 0, None)
            elif (
                self.visible
                and self._x11_mouse_overlay is not None
                and event.type == X.LeaveNotify
            ):
                self.pointer_over_window = False
                self.hovered_key = None
                if self._backspace_source == "mouse":
                    self._stop_backspace_hold()

    def _x11_pointer_coordinates(self, event):
        _, _, width, height = self._x11_mouse_overlay_geometry
        frame_height = (
            self.minimized_height if self.minimized else self.full_height
        )
        return (
            int(event.event_x * self.width / max(width, 1)),
            int(event.event_y * frame_height / max(height, 1))
        )

    def _update_x11_mouse_overlay(self):
        if self._x11_display is None or not self.visible:
            return

        x, y, width, height = cv2.getWindowImageRect(self.WINDOW_NAME)
        if width <= 0 or height <= 0:
            return

        from Xlib import X

        geometry = (int(x), int(y), int(width), int(height))
        if self._x11_mouse_overlay is None:
            # Intercept clicks before the WM focuses the managed OpenCV window.
            self._x11_mouse_overlay = self._x11_root.create_window(
                *geometry,
                0,
                0,
                X.InputOnly,
                X.CopyFromParent,
                override_redirect=1,
                event_mask=(
                    X.PointerMotionMask
                    | X.ButtonPressMask
                    | X.ButtonReleaseMask
                    | X.EnterWindowMask
                    | X.LeaveWindowMask
                )
            )

        geometry_changed = geometry != self._x11_mouse_overlay_geometry
        now = time.monotonic()
        should_raise = (
            geometry_changed
            or not self._x11_mouse_overlay_mapped
            or now - self._x11_mouse_overlay_last_raise >= 0.5
        )
        if geometry_changed:
            self._x11_mouse_overlay.configure(
                x=geometry[0],
                y=geometry[1],
                width=geometry[2],
                height=geometry[3]
            )
            self._x11_mouse_overlay_geometry = geometry

        if should_raise:
            self._x11_window.configure(stack_mode=X.Above)
            self._x11_mouse_overlay.configure(stack_mode=X.Above)
            self._x11_mouse_overlay_last_raise = now

        if not self._x11_mouse_overlay_mapped:
            self._x11_mouse_overlay.map()
            self._x11_mouse_overlay_mapped = True
        self._x11_display.flush()

    def _set_x11_mouse_overlay_visible(self, visible):
        if self._x11_mouse_overlay is None:
            return

        if visible and not self._x11_mouse_overlay_mapped:
            self._x11_mouse_overlay.map()
            self._x11_mouse_overlay_mapped = True
        elif not visible and self._x11_mouse_overlay_mapped:
            self._x11_mouse_overlay.unmap()
            self._x11_mouse_overlay_mapped = False
        self._x11_display.sync()

    def move_selection(self, direction):
        location = next(
            (
                (row_index, key_index)
                for row_index, row in enumerate(NAVIGATION_ROWS)
                for key_index, key in enumerate(row)
                if key is self.selected_key
            ),
            None
        )
        if location is None:
            self.selected_key = KEY_ROWS[2][1]
            location = (3, 1)

        row_index, key_index = location
        if direction == "left":
            key_index = (key_index - 1) % len(NAVIGATION_ROWS[row_index])
        elif direction == "right":
            key_index = (key_index + 1) % len(NAVIGATION_ROWS[row_index])
        elif direction in ("up", "down"):
            target_row = (
                row_index + (-1 if direction == "up" else 1)
            ) % len(NAVIGATION_ROWS)
            current_x = self._key_centers.get(self.selected_key, (0, 0))[0]
            self.selected_key = min(
                NAVIGATION_ROWS[target_row],
                key=lambda candidate: abs(
                    self._key_centers.get(candidate, (0, 0))[0] - current_x
                )
            )
            return

        self.selected_key = NAVIGATION_ROWS[row_index][key_index]

    def _set_native_visibility(self, visible):
        if self._qt_overlay_managed:
            if self._qt_show_overlay is not None:
                self._qt_show_overlay(visible)
            return

        if self._x11_window is not None:
            if visible:
                self._x11_window.map()
            else:
                self._x11_window.unmap()
                # The WM does not reliably remap an externally hidden Qt window.
                self._x11_window.change_attributes(override_redirect=True)
            self._x11_display.sync()
        else:
            if visible and not self._opened:
                cv2.namedWindow(self.WINDOW_NAME, cv2.WINDOW_AUTOSIZE)
                cv2.setMouseCallback(self.WINDOW_NAME, self._on_keyboard_mouse)
                self._opened = True
                cv2.imshow(self.WINDOW_NAME, self._render())
                self._set_topmost()
            elif not visible and self._opened:
                cv2.destroyWindow(self.WINDOW_NAME)
                self._opened = False

    @staticmethod
    def _point_in_rect(x, y, rect):
        left, top, right, bottom = rect
        return left <= x < right and top <= y < bottom

    def _configure_x11_window(self, x11_display, previous_focus):
        from Xlib import X, Xatom, Xutil, error
        from Xlib.protocol import event

        root = x11_display.screen().root
        pid_atom = x11_display.intern_atom("_NET_WM_PID")
        supported_atom = x11_display.intern_atom("_NET_SUPPORTED")
        state_atom = x11_display.intern_atom("_NET_WM_STATE")
        above_atom = x11_display.intern_atom("_NET_WM_STATE_ABOVE")
        name_atoms = (
            x11_display.intern_atom("_NET_WM_NAME"),
            x11_display.intern_atom("WM_NAME"),
        )
        supported_property = root.get_full_property(
            supported_atom, Xatom.ATOM
        )
        supported_atoms = (
            set(supported_property.value)
            if supported_property is not None
            else set()
        )
        if state_atom not in supported_atoms or above_atom not in supported_atoms:
            raise RuntimeError(
                "The Linux X11 window manager does not advertise support for "
                "always-on-top windows."
            )

        def find_keyboard_window():
            windows = [root]
            while windows:
                parent = windows.pop()
                try:
                    children = parent.query_tree().children
                except error.BadWindow:
                    continue

                for window in children:
                    pid_property = window.get_full_property(
                        pid_atom, X.AnyPropertyType
                    )
                    if (
                        pid_property is not None
                        and pid_property.value[0] != os.getpid()
                    ):
                        windows.append(window)
                        continue

                    for name_atom in name_atoms:
                        name_property = window.get_full_property(
                            name_atom, X.AnyPropertyType
                        )
                        if name_property is None:
                            continue

                        name = name_property.value
                        if not isinstance(name, str):
                            name = bytes(name).decode("utf-8", "replace")
                        name = name.rstrip("\0")
                        if name == self.WINDOW_NAME:
                            return window

                    windows.append(window)
            return None

        window = find_keyboard_window()
        if window is None:
            raise RuntimeError(
                "Could not locate the FacePilot Keyboard X11 window; "
                "cannot ensure it stays non-focusable."
            )
        self._x11_window = window

        hints_atom = x11_display.intern_atom("WM_HINTS")
        hints_property = window.get_full_property(
            hints_atom, X.AnyPropertyType
        )
        hints = list(hints_property.value[:9]) if hints_property is not None else []
        hints.extend([0] * (9 - len(hints)))
        hints[0] = int(hints[0]) | Xutil.InputHint
        hints[1] = 0
        window.change_property(hints_atom, hints_atom, 32, hints)

        take_focus_atom = x11_display.intern_atom("WM_TAKE_FOCUS")
        protocols = window.get_wm_protocols()
        if take_focus_atom in protocols:
            window.set_wm_protocols(
                [protocol for protocol in protocols if protocol != take_focus_atom]
            )

        window_type_atom = x11_display.intern_atom("_NET_WM_WINDOW_TYPE")
        utility_atom = x11_display.intern_atom("_NET_WM_WINDOW_TYPE_UTILITY")
        window.change_property(
            window_type_atom,
            Xatom.ATOM,
            32,
            [utility_atom]
        )

        states = (
            above_atom,
            x11_display.intern_atom("_NET_WM_STATE_SKIP_TASKBAR"),
            x11_display.intern_atom("_NET_WM_STATE_SKIP_PAGER"),
        )
        for state in states:
            root.send_event(
                event.ClientMessage(
                    window=window,
                    client_type=state_atom,
                    data=(32, [1, state, 0, 1, 0])
                ),
                event_mask=X.SubstructureRedirectMask | X.SubstructureNotifyMask
            )

        x11_display.sync()

        updated_hints = window.get_full_property(
            hints_atom, X.AnyPropertyType
        )
        if updated_hints is None or updated_hints.value[1] != 0:
            raise RuntimeError(
                "Could not set the non-focusable X11 keyboard hint."
            )

        if hasattr(previous_focus, "set_input_focus"):
            previous_focus.set_input_focus(X.RevertToParent, X.CurrentTime)
        else:
            x11_display.set_input_focus(
                previous_focus,
                X.RevertToParent,
                X.CurrentTime
            )
        x11_display.sync()

    def _set_topmost(self):
        topmost_property = getattr(cv2, "WND_PROP_TOPMOST", None)
        if topmost_property is None:
            return

        try:
            cv2.setWindowProperty(
                self.WINDOW_NAME,
                topmost_property,
                1
            )
        except cv2.error as error:
            print(f"[WARNING] Could not keep keyboard on top: {error}")

    def is_pointer_over_window(self):
        self._update_pointer_state()
        return self.pointer_over_window

    def _update_pointer_state(self):
        if not self._opened or not self.visible:
            self.pointer_over_window = False
            self.hovered_key = None
            return

        if self._qt_overlay_managed:
            if self._qt_overlay_geometry is None:
                self.pointer_over_window = False
                self.hovered_key = None
                return
            window_x, window_y, window_width, window_height = (
                self._qt_overlay_geometry
            )
        else:
            window_x, window_y, window_width, window_height = cv2.getWindowImageRect(
                self.WINDOW_NAME
            )
        if window_width <= 0 or window_height <= 0:
            self.pointer_over_window = False
            self.hovered_key = None
            return

        position = pyautogui.position()
        height = self.minimized_height if self.minimized else self.full_height
        x = int((position.x - window_x) * self.width / window_width)
        y = int((position.y - window_y) * height / window_height)
        self.pointer_over_window = 0 <= x < self.width and 0 <= y < height
        self.hovered_key = self._hit_test(x, y) if self.pointer_over_window else None

    def _hit_test(self, x, y):
        for left, top, right, bottom, key in self._hit_regions:
            if left <= x < right and top <= y < bottom:
                return key
        return None

    def _render(self):
        height = self.minimized_height if self.minimized else self.full_height
        frame = np.full((height, self.width, 3), self.BACKGROUND, dtype=np.uint8)
        if self._keyboard_layout is not None:
            self.language = self._keyboard_layout.current_language()
        self._render_language = self.language
        self._hit_regions = []
        self._key_centers = {}

        if self.minimized:
            key = SHOW_KEY
            rect = (12, 9, self.width - 12, height - 9)
            self._draw_key(frame, rect, key)
            self._hit_regions.append((*rect, key))
            return frame

        cv2.putText(
            frame,
            "FacePilot Keyboard",
            (16, 25),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65 * self._accessibility_font_scale,
            self.TEXT_COLOR,
            2,
            cv2.LINE_AA
        )
        cv2.putText(
            frame,
            "Ctrl/Shift: next key | Hold Backspace: repeat | Wink: select",
            (16, 45),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.42 * self._accessibility_font_scale,
            self.MUTED_COLOR,
            1,
            cv2.LINE_AA
        )
        status = (
            f"CAPS {'ON' if self.caps_lock else 'OFF'}  "
            f"SHIFT {'ON' if self.shift_active else 'OFF'}  "
            f"CTRL {'ON' if self.ctrl_active else 'OFF'}"
        )
        if self.width >= 480:
            status_size = cv2.getTextSize(
                status,
                cv2.FONT_HERSHEY_SIMPLEX,
                0.4 * self._accessibility_font_scale,
                1,
            )[0]
            cv2.putText(
                frame,
                status,
                (self.width - status_size[0] - 14, 26),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.4 * self._accessibility_font_scale,
                self.MUTED_COLOR,
                1,
                cv2.LINE_AA
            )

        padding = 12
        gap_x = 6
        gap_y = 6
        mode_y = 54
        mode_height = 27
        mode_gap = 6
        mode_width = (
            self.width - 2 * padding - mode_gap * (len(MODE_KEYS) - 1)
        ) / len(MODE_KEYS)
        for index, key in enumerate(MODE_KEYS):
            left = padding + int(index * (mode_width + mode_gap))
            right = (
                self.width - padding
                if index == len(MODE_KEYS) - 1
                else left + int(mode_width)
            )
            rect = (left, mode_y, right, mode_y + mode_height)
            self._draw_key(frame, rect, key)
            self._hit_regions.append((*rect, key))
            self._key_centers[key] = (
                (rect[0] + rect[2]) / 2,
                (rect[1] + rect[3]) / 2
            )

        header_height = 88
        row_height = (
            height - header_height - 2 * padding - gap_y * (len(KEY_ROWS) - 1)
        ) / len(KEY_ROWS)
        y = header_height

        for row in KEY_ROWS:
            available_width = self.width - 2 * padding - gap_x * (len(row) - 1)
            unit_width = available_width / sum(key.weight for key in row)
            x = padding

            for key in row:
                key_width = int(unit_width * key.weight)
                rect = (
                    x,
                    int(y),
                    x + key_width,
                    int(y + row_height)
                )
                self._draw_key(frame, rect, key)
                self._hit_regions.append((*rect, key))
                self._key_centers[key] = (
                    (rect[0] + rect[2]) / 2,
                    (rect[1] + rect[3]) / 2
                )
                x += key_width + gap_x

            y += row_height + gap_y

        return frame

    def _draw_key(self, frame, rect, key):
        left, top, right, bottom = rect
        is_hovered = key is self.hovered_key
        is_activated = (
            key is self._last_activated
            and time.monotonic() - self._last_activated_at < 0.3
        )
        modifier_active = (
            key.action == "shift" and self.shift_active
        ) or (
            key.action == "ctrl" and self.ctrl_active
        ) or (
            key.action == "caps_lock" and self.caps_lock
        )
        mode_active = key.action == "mode" and key.value == self.mode
        is_selected = key is self.selected_key
        label_color = self.TEXT_COLOR
        if is_hovered:
            label_color = self.HOVER_TEXT_COLOR
        if is_selected:
            label_color = self.SELECTED_TEXT_COLOR
        if is_activated or modifier_active or mode_active:
            label_color = self.ACTIVE_TEXT_COLOR

        fill = self.KEY_COLOR
        if is_hovered:
            fill = self.HOVER_COLOR
        if is_selected:
            fill = self.SELECTED_COLOR
        if is_activated or modifier_active or mode_active:
            fill = self.ACTIVE_COLOR

        cv2.rectangle(frame, (left, top), (right, bottom), fill, -1)
        cv2.rectangle(
            frame,
            (left, top),
            (right, bottom),
            self.SELECTED_COLOR if is_selected else self.KEY_BORDER,
            3 if is_selected else 1
        )

        if key.action == "character":
            label = self._character_to_type(key)
            if label.isascii():
                scale = self._fit_font_scale(
                    label,
                    right - left - 12,
                    0.6 * self._accessibility_font_scale,
                )
                size = cv2.getTextSize(
                    label, cv2.FONT_HERSHEY_SIMPLEX, scale, 2
                )[0]
                text_x = left + (right - left - size[0]) // 2
                text_y = top + (bottom - top + size[1]) // 2
                cv2.putText(
                    frame,
                    label,
                    (text_x, text_y),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    scale,
                    label_color,
                    2,
                    cv2.LINE_AA
                )
            else:
                self._draw_unicode_label(frame, rect, label, color=label_color)

            shifted_label = self._character_to_type(
                key, not self._character_shifted(key)
            )
            if shifted_label != label:
                if shifted_label.isascii():
                    shifted_size = cv2.getTextSize(
                        shifted_label,
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.3 * self._accessibility_font_scale,
                        1
                    )[0]
                    cv2.putText(
                        frame,
                        shifted_label,
                        (right - shifted_size[0] - 5, top + shifted_size[1] + 4),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.3 * self._accessibility_font_scale,
                        self.MUTED_COLOR,
                        1,
                        cv2.LINE_AA
                    )
                else:
                    self._draw_unicode_label(frame, rect, shifted_label, small=True)
            return

        label = (
            ("EL" if self._render_language == "el" else "EN")
            if key.action == "language" and self._render_language in ("en", "el")
            else key.label
        )
        scale = self._fit_font_scale(
            label,
            right - left - 12,
            0.48 * self._accessibility_font_scale,
        )
        size = cv2.getTextSize(
            label, cv2.FONT_HERSHEY_SIMPLEX, scale, 1
        )[0]
        text_x = left + (right - left - size[0]) // 2
        text_y = top + (bottom - top + size[1]) // 2
        cv2.putText(
            frame,
            label,
            (text_x, text_y),
            cv2.FONT_HERSHEY_SIMPLEX,
            scale,
            label_color,
            2,
            cv2.LINE_AA
        )

    @staticmethod
    @lru_cache(maxsize=256)
    def _unicode_mask(label, size):
        font = None
        for font_path in (
            "DejaVuSans.ttf",
            "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
        ):
            try:
                font = ImageFont.truetype(font_path, size)
                break
            except OSError:
                continue
        if font is None:
            raise OSError("No Unicode-capable keyboard label font is available.")
        left, top, right, bottom = font.getbbox(label)
        image = Image.new("L", (max(1, right - left), max(1, bottom - top)))
        ImageDraw.Draw(image).text((-left, -top), label, font=font, fill=255)
        return np.asarray(image)

    def _draw_unicode_label(self, frame, rect, label, small=False, color=None):
        left, top, right, bottom = rect
        base_size = 12 if small else min(24, max(10, bottom - top - 8))
        size = min(
            36,
            max(8, round(base_size * self._accessibility_font_scale)),
        )
        mask = self._unicode_mask(label, size)
        if mask.shape[1] > right - left - 8:
            size = max(8, int(size * (right - left - 8) / mask.shape[1]))
            mask = self._unicode_mask(label, size)
        x = right - mask.shape[1] - 5 if small else left + (right - left - mask.shape[1]) // 2
        y = top + 4 if small else top + (bottom - top - mask.shape[0]) // 2
        area = frame[y:y + mask.shape[0], x:x + mask.shape[1]]
        alpha = mask[:, :, None].astype(np.float32) / 255
        color = color if color is not None else (
            self.MUTED_COLOR if small else self.TEXT_COLOR
        )
        area[:] = area * (1 - alpha) + np.array(color) * alpha

    @staticmethod
    def _fit_font_scale(text, max_width, preferred):
        text_width = cv2.getTextSize(
            text, cv2.FONT_HERSHEY_SIMPLEX, preferred, 1
        )[0][0]
        if text_width <= max_width:
            return preferred
        return max(0.25, preferred * max_width / max(text_width, 1))
