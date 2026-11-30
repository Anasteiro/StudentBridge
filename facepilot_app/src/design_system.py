"""Shared visual tokens and Qt styling for the FacePilot desktop app."""

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QApplication


SPACING = {"xs": 4, "sm": 8, "md": 12, "lg": 18, "xl": 24}
RADIUS = {"sm": 8, "md": 12, "lg": 16}
SHADOW = {"blur": 18, "offset_y": 3, "alpha": 20}
TYPE_SCALE = {
    "body": 13,
    "caption": 11,
    "section": 15,
    "page_title": 20,
    "brand": 22,
}

LIGHT_PALETTE = {
    "background": "#F5F7FB",
    "foreground": "#182338",
    "surface": "#FFFFFF",
    "control": "#EDF2F8",
    "border": "#DFE6F0",
    "muted": "#66758B",
    "accent": "#365FE8",
    "selection": "#EAF0FF",
    "active": "#16836A",
    "hover_foreground": "#FFFFFF",
    "keyboard_hover": "#294FC8",
    "keyboard_selected": "#365FE8",
    "keyboard_active": "#11765F",
    "keyboard_hover_foreground": "#FFFFFF",
    "keyboard_selected_foreground": "#FFFFFF",
    "keyboard_active_foreground": "#FFFFFF",
    "preview": "#E9EFF7",
}

DARK_PALETTE = {
    "background": "#0D1422",
    "foreground": "#E9EFF8",
    "surface": "#151F30",
    "control": "#202D42",
    "border": "#2A3A52",
    "muted": "#9AA9BE",
    "keyboard_muted": "#B9C9DE",
    "accent": "#6BCAD3",
    "selection": "#1C2C42",
    "active": "#25866E",
    "hover_foreground": "#0D1722",
    "keyboard_hover": "#247080",
    "keyboard_selected": "#176B80",
    "keyboard_active": "#1B735C",
    "keyboard_hover_foreground": "#FFFFFF",
    "keyboard_selected_foreground": "#FFFFFF",
    "keyboard_active_foreground": "#FFFFFF",
    "preview": "#101927",
}

HIGH_CONTRAST_PALETTE = {
    "background": "#FFFFFF",
    "foreground": "#101828",
    "surface": "#FFFFFF",
    "control": "#F1F5F9",
    "border": "#1D2939",
    "muted": "#344054",
    "accent": "#005FCC",
    "selection": "#E5EFFF",
    "active": "#146C43",
    "hover_foreground": "#FFFFFF",
    "keyboard_hover": "#004B9A",
    "keyboard_selected": "#005FCC",
    "keyboard_active": "#146C43",
    "keyboard_hover_foreground": "#FFFFFF",
    "keyboard_selected_foreground": "#FFFFFF",
    "keyboard_active_foreground": "#FFFFFF",
    "preview": "#FFFFFF",
}


def resolve_colors(preferences):
    dark = preferences["theme"] == "dark"
    if preferences["theme"] == "system":
        color_scheme = QApplication.styleHints().colorScheme()
        if color_scheme == Qt.ColorScheme.Dark:
            dark = True
        elif color_scheme == Qt.ColorScheme.Light:
            dark = False
        else:
            dark = (
                QApplication.palette()
                .color(QPalette.ColorRole.Window)
                .lightness()
                < 128
            )

    colors = dict(
        HIGH_CONTRAST_PALETTE
        if preferences["high_contrast"]
        else DARK_PALETTE
        if dark
        else LIGHT_PALETTE
    )
    background = preferences["background_color"] or colors["background"]
    foreground = preferences["foreground_color"] or colors["foreground"]
    colors.update(background=background, foreground=foreground, preview=background)

    if preferences["background_color"]:
        color = QColor(background)
        if color.lightness() >= 128:
            colors["surface"] = color.lighter(102).name().upper()
            colors["control"] = color.darker(103).name().upper()
        else:
            colors["surface"] = color.lighter(118).name().upper()
            colors["control"] = color.lighter(108).name().upper()
    if preferences["foreground_color"]:
        colors["muted"] = foreground
    if preferences["high_contrast"]:
        colors["border"] = foreground
    return colors


def build_stylesheet(colors, preferences):
    horizontal_padding, vertical_padding, minimum_height = {
        "compact": (SPACING["sm"], 5, 28),
        "comfortable": (SPACING["md"], 7, 34),
        "spacious": (SPACING["lg"], 10, 40),
    }[preferences["density"]]
    if preferences["increase_controls"]:
        horizontal_padding = round(horizontal_padding * 1.15)
        vertical_padding = round(vertical_padding * 1.15)
        minimum_height = round(minimum_height * 1.12)

    border_width = 2 if preferences["high_contrast"] else 1
    font_delta = preferences["font_size"] - TYPE_SCALE["body"]
    brand_size = TYPE_SCALE["brand"] + font_delta
    page_title_size = TYPE_SCALE["page_title"] + font_delta
    section_size = TYPE_SCALE["section"] + font_delta
    caption_size = TYPE_SCALE["caption"] + font_delta
    return f"""
        QMainWindow, QTabWidget::pane {{
            background-color: {colors["background"]};
            color: {colors["foreground"]};
        }}
        QWidget {{
            color: {colors["foreground"]};
            font-size: {preferences["font_size"]}px;
        }}
        QWidget#dashboardPage, QWidget#settingsPage,
        QWidget#accessibilityPage {{
            background-color: {colors["background"]};
        }}
        QDialog, QMessageBox, QInputDialog, QMenu {{
            background-color: {colors["surface"]};
            color: {colors["foreground"]};
        }}
        QLabel {{
            background: transparent;
        }}
        QTabWidget::pane {{
            border: none;
            top: -1px;
        }}
        QTabBar::tab {{
            background: transparent;
            color: {colors["muted"]};
            border: none;
            border-radius: {RADIUS["sm"]}px;
            padding: {vertical_padding}px {horizontal_padding}px;
            margin: 4px 3px;
            min-width: 82px;
        }}
        QTabBar::tab:selected {{
            background-color: {colors["selection"]};
            color: {colors["accent"]};
            font-weight: 650;
        }}
        QTabBar::tab:hover:!selected {{
            background-color: {colors["surface"]};
            color: {colors["foreground"]};
        }}
        QLabel#brandMark {{
            background-color: {colors["accent"]};
            color: {colors["hover_foreground"]};
            border-radius: {RADIUS["md"]}px;
            font-size: 15px;
            font-weight: 900;
        }}
        QLabel#title {{
            color: {colors["foreground"]};
            font-size: {brand_size}px;
            font-weight: 700;
        }}
        QLabel#pageTitle {{
            color: {colors["foreground"]};
            font-size: {page_title_size}px;
            font-weight: 700;
        }}
        QLabel#subtitle, QLabel#pageDescription {{
            color: {colors["muted"]};
        }}
        QLabel#fieldLabel {{
            color: {colors["muted"]};
            font-weight: 600;
        }}
        QLabel#sectionTitle {{
            color: {colors["foreground"]};
            font-size: {section_size}px;
            font-weight: 650;
        }}
        QLabel#profileDescription {{
            background-color: {colors["control"]};
            color: {colors["muted"]};
            border-radius: {RADIUS["sm"]}px;
            padding: 8px 10px;
        }}
        QFrame#previewFrame, QFrame#permissions, QFrame#metricsFrame,
        QGroupBox {{
            background-color: {colors["surface"]};
            border: {border_width}px solid {colors["border"]};
            border-radius: {RADIUS["md"]}px;
        }}
        QGroupBox {{
            margin-top: 12px;
            padding: 14px 12px 12px;
            font-weight: 650;
        }}
        QGroupBox::title {{
            subcontrol-origin: margin;
            left: 12px;
            padding: 0 5px;
            color: {colors["foreground"]};
        }}
        QFrame#previewFrame {{
            border-radius: {RADIUS["lg"]}px;
        }}
        QPushButton, QComboBox {{
            background-color: {colors["control"]};
            color: {colors["foreground"]};
            border: {border_width}px solid {colors["border"]};
            border-radius: {RADIUS["sm"]}px;
            padding: {vertical_padding}px {horizontal_padding}px;
            min-height: {minimum_height}px;
        }}
        QPushButton:hover, QComboBox:hover {{
            background-color: {colors["selection"]};
            border-color: {colors["accent"]};
        }}
        QPushButton:pressed {{
            background-color: {colors["accent"]};
            color: {colors["hover_foreground"]};
        }}
        QPushButton:disabled, QComboBox:disabled {{
            background-color: {colors["control"]};
            color: {colors["muted"]};
            border-color: {colors["border"]};
        }}
        QPushButton#primaryAction {{
            background-color: {colors["accent"]};
            color: {colors["hover_foreground"]};
            border: none;
            font-weight: 700;
        }}
        QPushButton#primaryAction:hover {{
            background-color: {colors["keyboard_hover"]};
        }}
        QPushButton#secondaryAction {{
            background-color: {colors["surface"]};
            font-weight: 600;
        }}
        QPushButton#dangerAction {{
            color: #A33B49;
        }}
        QPushButton:focus, QComboBox:focus, QSlider:focus,
        QCheckBox:focus {{
            border: {max(2, border_width)}px solid {colors["accent"]};
        }}
        QComboBox::drop-down {{
            border: none;
            width: 24px;
        }}
        QComboBox QAbstractItemView {{
            background-color: {colors["surface"]};
            color: {colors["foreground"]};
            border: {border_width}px solid {colors["border"]};
            selection-background-color: {colors["selection"]};
            selection-color: {colors["foreground"]};
            padding: 4px;
        }}
        QSlider::groove:horizontal {{
            background: {colors["control"]};
            border-radius: 3px;
            height: 6px;
        }}
        QSlider::handle:horizontal {{
            background: {colors["accent"]};
            border: 2px solid {colors["surface"]};
            border-radius: 8px;
            width: 16px;
            margin: -6px 0;
        }}
        QCheckBox::indicator {{
            width: {18 if not preferences["increase_controls"] else 22}px;
            height: {18 if not preferences["increase_controls"] else 22}px;
            border: {border_width}px solid {colors["border"]};
            border-radius: 5px;
            background-color: {colors["surface"]};
        }}
        QCheckBox::indicator:checked {{
            background-color: {colors["accent"]};
            border-color: {colors["accent"]};
        }}
        QLabel#permissionLabel {{
            background-color: {colors["control"]};
            border-radius: {RADIUS["sm"]}px;
            color: {colors["muted"]};
            padding: 7px 10px;
        }}
        QLabel#statusText {{
            color: {colors["foreground"]};
            font-weight: 600;
        }}
        QLabel#metric {{
            background-color: {colors["control"]};
            border-radius: {RADIUS["sm"]}px;
            color: {colors["muted"]};
            padding: 6px 10px;
        }}
        QLabel#statusBadge {{
            background-color: {colors["control"]};
            border-radius: 11px;
            color: {colors["muted"]};
            font-size: {caption_size}px;
            font-weight: 700;
            padding: 5px 10px;
        }}
        QLabel#statusBadge[state="live"] {{
            background-color: {colors["active"]};
            color: #FFFFFF;
        }}
        QLabel#statusBadge[state="working"] {{
            background-color: {colors["accent"]};
            color: {colors["hover_foreground"]};
        }}
        QLabel#statusBadge[state="error"] {{
            background-color: #9D3347;
            color: #FFFFFF;
        }}
        QFrame#accessibilityPreview {{
            background-color: {colors["preview"]};
            border: {border_width}px solid {colors["border"]};
            border-radius: {RADIUS["md"]}px;
            padding: 10px;
        }}
        QLabel#cameraPreview {{
            background-color: {colors["preview"]};
            border: {border_width}px solid {colors["border"]};
            border-radius: {RADIUS["md"]}px;
            color: {colors["muted"]};
            padding: 20px;
        }}
        QScrollArea, QScrollArea > QWidget > QWidget {{
            background: transparent;
            border: none;
        }}
        QScrollBar:vertical {{
            background: transparent;
            width: 10px;
            margin: 2px;
        }}
        QScrollBar::handle:vertical {{
            background: {colors["border"]};
            border-radius: 5px;
            min-height: 24px;
        }}
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0;
        }}
        QToolTip {{
            background-color: {colors["foreground"]};
            color: {colors["background"]};
            border: none;
            padding: 5px 8px;
        }}
    """
