"""Persistent accessibility profiles and their desktop settings page."""

import copy
import json
import re

from PySide6.QtCore import QSettings, Qt, Signal
from PySide6.QtGui import QColor, QFontDatabase
from PySide6.QtWidgets import (
    QCheckBox,
    QColorDialog,
    QComboBox,
    QFormLayout,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSlider,
    QVBoxLayout,
    QWidget,
)


DEFAULT_PREFERENCES = {
    "font_size": 13,
    "font_family": "",
    "letter_spacing": 0,
    "word_spacing": 0,
    "theme": "dark",
    "foreground_color": "",
    "background_color": "",
    "high_contrast": False,
    "density": "comfortable",
    "increase_controls": False,
    "focus_mode": False,
}

PROFILE_TEMPLATES = {
    "Default": {},
    "Dyslexia-friendly": {
        "font_size": 18,
        "letter_spacing": 1,
        "word_spacing": 2,
        "theme": "light",
        "foreground_color": "#30291F",
        "background_color": "#FFF4DD",
        "density": "comfortable",
    },
    "ADHD-friendly": {
        "font_size": 16,
        "density": "spacious",
        "increase_controls": True,
        "focus_mode": True,
    },
    "High contrast": {
        "font_size": 17,
        "theme": "light",
        "foreground_color": "#101828",
        "background_color": "#FFFFFF",
        "high_contrast": True,
        "increase_controls": True,
        "density": "spacious",
    },
}

_PROFILE_KEY = "accessibility/profiles"
_ACTIVE_PROFILE_KEY = "accessibility/active_profile"
_PROFILE_VERSION_KEY = "accessibility/profile_version"
_PROFILE_VERSION = 6
_LEGACY_DEFAULT_PREFERENCES = {
    **DEFAULT_PREFERENCES,
    "font_size": 14,
    "theme": "dark",
}
_LEGACY_PROFILE_TEMPLATES = {
    "Default": {},
    "Dyslexia-friendly": {
        "font_size": 18,
        "letter_spacing": 2,
        "word_spacing": 3,
        "density": "spacious",
    },
    "ADHD-friendly": {
        "font_size": 16,
        "density": "comfortable",
        "increase_controls": True,
        "focus_mode": True,
    },
    "High contrast": {
        "theme": "dark",
        "foreground_color": "#FFFFFF",
        "background_color": "#000000",
        "high_contrast": True,
        "increase_controls": True,
    },
}
_VERSION_3_DEFAULT_PREFERENCES = {
    **DEFAULT_PREFERENCES,
    "theme": "dark",
}
_VERSION_3_PROFILE_TEMPLATES = {
    "Default": {},
    "Dyslexia-friendly": {
        "font_size": 22,
        "letter_spacing": 2,
        "word_spacing": 4,
        "theme": "light",
        "foreground_color": "#30291F",
        "background_color": "#FFF4DD",
        "density": "spacious",
        "increase_controls": True,
    },
    "ADHD-friendly": {
        "font_size": 16,
        "theme": "light",
        "foreground_color": "#172337",
        "background_color": "#EFF4FB",
        "density": "spacious",
        "increase_controls": True,
        "focus_mode": True,
    },
    "High contrast": {
        "font_size": 17,
        "theme": "light",
        "foreground_color": "#101828",
        "background_color": "#FFFFFF",
        "high_contrast": True,
        "increase_controls": True,
        "density": "spacious",
    },
}
_VERSION_4_DEFAULT_PREFERENCES = {
    **DEFAULT_PREFERENCES,
    "theme": "light",
}
_VERSION_4_PROFILE_TEMPLATES = {
    "Default": {},
    "Dyslexia-friendly": {
        "font_size": 18,
        "letter_spacing": 1,
        "word_spacing": 2,
        "theme": "light",
        "foreground_color": "#30291F",
        "background_color": "#FFF4DD",
        "density": "comfortable",
    },
    "ADHD-friendly": {
        "font_size": 16,
        "theme": "light",
        "density": "spacious",
        "increase_controls": True,
        "focus_mode": True,
    },
    "High contrast": {
        "font_size": 17,
        "theme": "light",
        "foreground_color": "#101828",
        "background_color": "#FFFFFF",
        "high_contrast": True,
        "increase_controls": True,
        "density": "spacious",
    },
}
_PROFILE_DESCRIPTIONS = {
    "Default": "A polished, balanced layout for everyday use.",
    "Dyslexia-friendly": (
        "Larger text, wider letter and word spacing, and a warm paper-like "
        "background."
    ),
    "ADHD-friendly": (
        "A calmer, roomier version of the default theme with secondary metrics hidden."
    ),
    "High contrast": (
        "A bright white canvas, dark text, crisp borders, and clear blue focus states."
    ),
}
_THEMES = {"system", "dark", "light"}
_DENSITIES = {"compact", "comfortable", "spacious"}
_COLOR_PATTERN = re.compile(r"#[0-9A-Fa-f]{6}\Z")


def _validate_profile_name(name):
    normalized = name.strip()
    if not normalized:
        raise ValueError("Profile name cannot be empty.")
    if len(normalized) > 40:
        raise ValueError("Profile names must be 40 characters or fewer.")
    return normalized


def _normalize_preferences(preferences):
    if not isinstance(preferences, dict):
        raise ValueError("Accessibility profile settings must be an object.")

    normalized = copy.deepcopy(DEFAULT_PREFERENCES)
    normalized.update(preferences)

    for key, low, high in (
        ("font_size", 10, 40),
        ("letter_spacing", 0, 5),
        ("word_spacing", 0, 10),
    ):
        value = normalized[key]
        if type(value) is not int or not low <= value <= high:
            raise ValueError(f"{key} must be an integer from {low} to {high}.")

    if not isinstance(normalized["font_family"], str):
        raise ValueError("Font family must be a string.")
    if normalized["theme"] not in _THEMES:
        raise ValueError("Theme must be system, dark, or light.")
    if normalized["density"] not in _DENSITIES:
        raise ValueError("Density must be compact, comfortable, or spacious.")
    for key in ("high_contrast", "increase_controls", "focus_mode"):
        if type(normalized[key]) is not bool:
            raise ValueError(f"{key} must be enabled or disabled.")
    for key in ("foreground_color", "background_color"):
        value = normalized[key]
        if value and (
            not isinstance(value, str) or not _COLOR_PATTERN.fullmatch(value)
        ):
            raise ValueError(f"{key} must be empty or a six-digit hex color.")

    return normalized


class AccessibilityProfileStore:
    """Stores independent, user-editable profiles using Qt's settings backend."""

    def __init__(self, settings=None):
        self.settings = settings or QSettings("FacePilot", "FacePilot")
        self._profiles = self._load_profiles()
        active = self.settings.value(_ACTIVE_PROFILE_KEY, "Default")
        self._active_profile = (
            active if active in self._profiles else next(iter(self._profiles))
        )
        self._save()

    @property
    def profile_names(self):
        return tuple(self._profiles)

    @property
    def active_profile(self):
        return self._active_profile

    @property
    def current_preferences(self):
        return copy.deepcopy(self._profiles[self._active_profile])

    def select_profile(self, name):
        if name not in self._profiles:
            raise ValueError(f"Unknown accessibility profile: {name}")
        self._active_profile = name
        self._save()

    def update_current(self, updates):
        if not isinstance(updates, dict):
            raise ValueError("Accessibility changes must be an object.")
        candidate = copy.deepcopy(self._profiles[self._active_profile])
        candidate.update(updates)
        self._profiles[self._active_profile] = _normalize_preferences(candidate)
        self._save()
        return self.current_preferences

    def create_profile(self, name):
        name = self._new_profile_name(name)
        self._profiles[name] = copy.deepcopy(DEFAULT_PREFERENCES)
        self._active_profile = name
        self._save()

    def duplicate_current(self, name):
        name = self._new_profile_name(name)
        self._profiles[name] = self.current_preferences
        self._active_profile = name
        self._save()

    def rename_current(self, name):
        name = self._new_profile_name(name, allow_current=True)
        if name == self._active_profile:
            return
        profiles = {}
        for profile_name, preferences in self._profiles.items():
            profiles[name if profile_name == self._active_profile else profile_name] = (
                preferences
            )
        self._profiles = profiles
        self._active_profile = name
        self._save()

    def delete_current(self):
        if len(self._profiles) == 1:
            raise ValueError("At least one accessibility profile must remain.")
        del self._profiles[self._active_profile]
        self._active_profile = next(iter(self._profiles))
        self._save()

    def reset_current(self):
        self._profiles[self._active_profile] = copy.deepcopy(DEFAULT_PREFERENCES)
        self._save()
        return self.current_preferences

    def _new_profile_name(self, name, allow_current=False):
        name = _validate_profile_name(name)
        if name in self._profiles and not (
            allow_current and name == self._active_profile
        ):
            raise ValueError(f'Profile "{name}" already exists.')
        return name

    def _load_profiles(self):
        raw = self.settings.value(_PROFILE_KEY, "")
        if not raw:
            return {
                name: _normalize_preferences(
                    {**DEFAULT_PREFERENCES, **preferences}
                )
                for name, preferences in PROFILE_TEMPLATES.items()
            }

        try:
            decoded = json.loads(raw)
        except (TypeError, json.JSONDecodeError) as error:
            raise ValueError("Saved accessibility profiles are invalid.") from error
        if not isinstance(decoded, dict) or not decoded:
            raise ValueError("Saved accessibility profiles are empty or invalid.")

        try:
            version = int(self.settings.value(_PROFILE_VERSION_KEY, 1))
        except (TypeError, ValueError) as error:
            raise ValueError("Saved accessibility profile version is invalid.") from error
        if version > _PROFILE_VERSION:
            raise ValueError(
                "Accessibility settings were saved by a newer FacePilot version."
            )

        profiles = {}
        for name, preferences in decoded.items():
            normalized_name = _validate_profile_name(name)
            normalized = _normalize_preferences(preferences)
            if version < 2:
                legacy_defaults = {
                    **_LEGACY_DEFAULT_PREFERENCES,
                    **_LEGACY_PROFILE_TEMPLATES.get(normalized_name, {}),
                }
                if (
                    normalized_name in _LEGACY_PROFILE_TEMPLATES
                    and normalized
                    == _normalize_preferences(legacy_defaults)
                ):
                    normalized = _normalize_preferences(
                        {
                            **DEFAULT_PREFERENCES,
                            **PROFILE_TEMPLATES[normalized_name],
                        }
                    )
                else:
                    normalized["font_size"] = min(
                        40, max(10, round(normalized["font_size"] * 4 / 3))
                    )
            if (
                version < 3
                and normalized_name == "High contrast"
                and normalized["high_contrast"]
                and normalized["theme"] == "dark"
                and normalized["foreground_color"] == "#FFFFFF"
                and normalized["background_color"] == "#000000"
            ):
                normalized["theme"] = PROFILE_TEMPLATES["High contrast"]["theme"]
                normalized["foreground_color"] = PROFILE_TEMPLATES[
                    "High contrast"
                ]["foreground_color"]
                normalized["background_color"] = PROFILE_TEMPLATES[
                    "High contrast"
                ]["background_color"]
            if (
                version < 4
                and normalized_name in _VERSION_3_PROFILE_TEMPLATES
            ):
                previous = _normalize_preferences(
                    {
                        **_VERSION_3_DEFAULT_PREFERENCES,
                        **_VERSION_3_PROFILE_TEMPLATES[normalized_name],
                    }
                )
                current = _normalize_preferences(
                    {
                        **DEFAULT_PREFERENCES,
                        **PROFILE_TEMPLATES[normalized_name],
                    }
                )
                for key, previous_value in previous.items():
                    if normalized[key] == previous_value:
                        normalized[key] = current[key]
            if (
                version < 5
                and normalized_name in _VERSION_4_PROFILE_TEMPLATES
            ):
                previous = _normalize_preferences(
                    {
                        **_VERSION_4_DEFAULT_PREFERENCES,
                        **_VERSION_4_PROFILE_TEMPLATES[normalized_name],
                    }
                )
                current = _normalize_preferences(
                    {
                        **DEFAULT_PREFERENCES,
                        **PROFILE_TEMPLATES[normalized_name],
                    }
                )
                for key, previous_value in previous.items():
                    if normalized[key] == previous_value:
                        normalized[key] = current[key]
            if version < 6 and normalized_name == "Default":
                normalized["theme"] = "dark"
                normalized["high_contrast"] = False
                normalized["foreground_color"] = ""
                normalized["background_color"] = ""
            profiles[normalized_name] = normalized
        return profiles

    def _save(self):
        self.settings.setValue(
            _PROFILE_KEY,
            json.dumps(self._profiles, ensure_ascii=False),
        )
        self.settings.setValue(_ACTIVE_PROFILE_KEY, self._active_profile)
        self.settings.setValue(_PROFILE_VERSION_KEY, _PROFILE_VERSION)
        self.settings.sync()
        if self.settings.status() != QSettings.Status.NoError:
            raise OSError("Could not save FacePilot accessibility preferences.")


class AccessibilitySettingsPage(QWidget):
    """Live accessibility controls backed by an editable profile store."""

    preferences_changed = Signal(object)

    def __init__(self, store=None, parent=None):
        super().__init__(parent)
        self.store = store or AccessibilityProfileStore()
        self.setObjectName("accessibilityPage")
        self.setAccessibleName("Accessibility settings")
        self._build_ui()
        self._load_current_profile()

    @property
    def current_preferences(self):
        return self.store.current_preferences

    def _build_ui(self):
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        contents = QWidget()
        contents.setObjectName("accessibilityContent")
        layout = QVBoxLayout(contents)
        layout.setContentsMargins(26, 22, 26, 24)
        layout.setSpacing(14)
        heading = QLabel("Accessibility")
        heading.setObjectName("pageTitle")
        description = QLabel(
            "Personalize how FacePilot looks and feels. Changes save to the "
            "selected profile and apply immediately."
        )
        description.setObjectName("pageDescription")
        description.setWordWrap(True)
        layout.addWidget(heading)
        layout.addWidget(description)

        profiles = QGroupBox("Profiles")
        profiles.setObjectName("profileCard")
        profiles_layout = QVBoxLayout(profiles)
        profiles_layout.setSpacing(10)
        profile_row = QHBoxLayout()
        profile_row.setSpacing(8)
        self.profile_selector = QComboBox()
        self.profile_selector.setAccessibleName("Accessibility profile")
        self.profile_selector.setToolTip(
            "Choose a starting profile; every profile remains individually editable."
        )
        self.create_profile_button = QPushButton("Create")
        self.create_profile_button.setToolTip(
            "Start a new profile from the default accessibility settings."
        )
        self.duplicate_profile_button = QPushButton("Duplicate")
        self.duplicate_profile_button.setToolTip(
            "Copy the active profile and all its current settings."
        )
        self.rename_profile_button = QPushButton("Rename")
        self.rename_profile_button.setToolTip("Rename the active profile.")
        self.delete_profile_button = QPushButton("Delete")
        self.delete_profile_button.setToolTip("Delete the active profile.")
        profile_actions = QHBoxLayout()
        profile_actions.setSpacing(8)
        profile_actions.addStretch(1)
        for button in (
            self.create_profile_button,
            self.duplicate_profile_button,
            self.rename_profile_button,
            self.delete_profile_button,
        ):
            style = (
                "dangerAction"
                if button is self.delete_profile_button
                else "secondaryAction"
            )
            button.setObjectName(style)
            profile_actions.addWidget(button)
        profile_row.addWidget(self.profile_selector)
        profiles_layout.addLayout(profile_row)
        profiles_layout.addLayout(profile_actions)
        self.profile_description = QLabel()
        self.profile_description.setObjectName("profileDescription")
        self.profile_description.setWordWrap(True)
        profiles_layout.addWidget(self.profile_description)
        layout.addWidget(profiles)

        appearance = QGroupBox("Visual accessibility")
        appearance.setObjectName("visualCard")
        appearance_layout = QFormLayout(appearance)
        (
            self.font_size_slider,
            self.font_size_widget,
            self.font_size_value,
        ) = self._make_slider(
            10, 40, "px"
        )
        self.font_size_slider.setAccessibleName("Font size in pixels")
        self.font_size_slider.setToolTip(
            "Change the size of FacePilot interface text and virtual-keyboard labels."
        )
        self.font_family_selector = QComboBox()
        self._populate_font_families()
        self.font_family_selector.setAccessibleName("Font family")
        self.font_family_selector.setToolTip(
            "Choose a readable installed font. Dyslexia-oriented fonts appear "
            "only when installed on this computer."
        )
        (
            self.letter_spacing_slider,
            self.letter_spacing_widget,
            self.letter_spacing_value,
        ) = self._make_slider(
            0, 5, "px"
        )
        self.letter_spacing_slider.setAccessibleName("Letter spacing in pixels")
        self.letter_spacing_slider.setToolTip(
            "Add space between characters in the interface."
        )
        (
            self.word_spacing_slider,
            self.word_spacing_widget,
            self.word_spacing_value,
        ) = self._make_slider(
            0, 10, "px"
        )
        self.word_spacing_slider.setAccessibleName("Word spacing in pixels")
        self.word_spacing_slider.setToolTip(
            "Add space between words in the interface."
        )
        self.theme_selector = self._make_combo(
            (("System", "system"), ("Dark", "dark"), ("Light", "light")),
            "Theme",
        )
        self.density_selector = self._make_combo(
            (
                ("Compact", "compact"),
                ("Comfortable", "comfortable"),
                ("Spacious", "spacious"),
            ),
            "Content density",
        )
        self.theme_selector.setToolTip(
            "System follows macOS appearance; Dark and Light set a fixed theme."
        )
        self.density_selector.setToolTip(
            "Adjust padding around interface controls."
        )
        self.high_contrast_checkbox = QCheckBox("High contrast")
        self.high_contrast_checkbox.setToolTip(
            "Use stronger borders and a high-contrast accent color."
        )
        self.increase_controls_checkbox = QCheckBox(
            "Increase interface element sizes"
        )
        self.increase_controls_checkbox.setToolTip(
            "Make buttons, tabs, and the virtual keyboard larger."
        )
        self.foreground_button = QPushButton("Theme default")
        self.foreground_button.setAccessibleName("Choose text color")
        self.foreground_button.setToolTip(
            "Choose a custom foreground color, or reset the profile to use its theme."
        )
        self.background_button = QPushButton("Theme default")
        self.background_button.setAccessibleName("Choose background color")
        self.background_button.setToolTip(
            "Choose a custom interface and keyboard background color."
        )
        appearance_layout.addRow("Text size", self.font_size_widget)
        appearance_layout.addRow("Font family", self.font_family_selector)
        appearance_layout.addRow("Letter spacing", self.letter_spacing_widget)
        appearance_layout.addRow("Word spacing", self.word_spacing_widget)
        appearance_layout.addRow("Theme", self.theme_selector)
        appearance_layout.addRow("Content density", self.density_selector)
        appearance_layout.addRow(self.high_contrast_checkbox)
        appearance_layout.addRow(self.increase_controls_checkbox)
        appearance_layout.addRow("Text color", self.foreground_button)
        appearance_layout.addRow("Background color", self.background_button)
        layout.addWidget(appearance)

        focus_group = QGroupBox("Focus")
        focus_group.setObjectName("focusCard")
        focus_layout = QVBoxLayout(focus_group)
        self.focus_mode_checkbox = QCheckBox(
            "Focus mode — hide live direction, eye, and FPS metrics"
        )
        self.focus_mode_checkbox.setToolTip(
            "Keep the camera status and controls visible while hiding secondary metrics."
        )
        focus_layout.addWidget(self.focus_mode_checkbox)
        layout.addWidget(focus_group)

        preview_group = QGroupBox("Live preview")
        preview_group.setObjectName("previewCard")
        preview_layout = QVBoxLayout(preview_group)
        self.preview_frame = QFrame()
        self.preview_frame.setObjectName("accessibilityPreview")
        preview_frame_layout = QVBoxLayout(self.preview_frame)
        self.preview_text = QLabel(
            "Preview: Face tracking is ready. Clear text and controls stay visible."
        )
        self.preview_button = QPushButton("Preview control")
        preview_frame_layout.addWidget(self.preview_text)
        preview_frame_layout.addWidget(self.preview_button)
        preview_layout.addWidget(self.preview_frame)
        layout.addWidget(preview_group)

        self.reset_button = QPushButton("Reset to Defaults")
        self.reset_button.setObjectName("secondaryAction")
        self.reset_button.setToolTip("Reset the active profile without changing others.")
        layout.addWidget(self.reset_button, alignment=Qt.AlignmentFlag.AlignLeft)
        layout.addStretch(1)
        scroll.setWidget(contents)
        outer_layout.addWidget(scroll)

        self.profile_selector.currentTextChanged.connect(
            self._select_profile
        )
        self.create_profile_button.clicked.connect(self._create_profile)
        self.duplicate_profile_button.clicked.connect(self._duplicate_profile)
        self.rename_profile_button.clicked.connect(self._rename_profile)
        self.delete_profile_button.clicked.connect(self._delete_profile)
        self.reset_button.clicked.connect(self._reset_profile)
        self.font_size_slider.valueChanged.connect(
            lambda value: self._update({"font_size": value})
        )
        self.font_family_selector.currentIndexChanged.connect(
            self._font_family_changed
        )
        self.letter_spacing_slider.valueChanged.connect(
            lambda value: self._update({"letter_spacing": value})
        )
        self.word_spacing_slider.valueChanged.connect(
            lambda value: self._update({"word_spacing": value})
        )
        self.theme_selector.currentIndexChanged.connect(
            lambda: self._update({"theme": self.theme_selector.currentData()})
        )
        self.density_selector.currentIndexChanged.connect(
            lambda: self._update({"density": self.density_selector.currentData()})
        )
        self.high_contrast_checkbox.toggled.connect(
            lambda value: self._update({"high_contrast": value})
        )
        self.increase_controls_checkbox.toggled.connect(
            lambda value: self._update({"increase_controls": value})
        )
        self.focus_mode_checkbox.toggled.connect(
            lambda value: self._update({"focus_mode": value})
        )
        self.foreground_button.clicked.connect(
            lambda: self._choose_color("foreground_color", "Text color")
        )
        self.background_button.clicked.connect(
            lambda: self._choose_color("background_color", "Background color")
        )

    @staticmethod
    def _make_slider(minimum, maximum, unit):
        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setRange(minimum, maximum)
        slider.setAccessibleName(f"Text spacing or size in {unit}")
        slider.setToolTip(f"Use the arrow keys for precise {unit} adjustments.")
        value_label = QLabel()
        slider.valueChanged.connect(
            lambda value: value_label.setText(f"{value} {unit}")
        )
        row = QHBoxLayout()
        row.addWidget(slider, 1)
        row.addWidget(value_label)
        container = QWidget()
        container.setLayout(row)
        return slider, container, value_label

    @staticmethod
    def _make_combo(items, accessible_name):
        combo = QComboBox()
        combo.setAccessibleName(accessible_name)
        for label, value in items:
            combo.addItem(label, value)
        return combo

    def _populate_font_families(self):
        self.font_family_selector.addItem("System default", "")
        available = {
            family.casefold(): family for family in QFontDatabase.families()
        }
        for family in (
            "Arial",
            "Verdana",
            "Tahoma",
            "Trebuchet MS",
            "OpenDyslexic",
            "OpenDyslexic 3",
            "Dyslexie",
            "Lexie Readable",
        ):
            installed = available.get(family.casefold())
            if installed:
                self.font_family_selector.addItem(installed, installed)

    def _load_current_profile(self):
        preferences = self.store.current_preferences
        self.profile_selector.blockSignals(True)
        self.profile_selector.clear()
        self.profile_selector.addItems(self.store.profile_names)
        self.profile_selector.setCurrentText(self.store.active_profile)
        self.profile_selector.blockSignals(False)

        self._set_value(self.font_size_slider, preferences["font_size"])
        self._set_value(self.letter_spacing_slider, preferences["letter_spacing"])
        self._set_value(self.word_spacing_slider, preferences["word_spacing"])
        self._set_value(self.theme_selector, preferences["theme"])
        self._set_value(self.density_selector, preferences["density"])
        self._set_value(
            self.font_family_selector, preferences["font_family"]
        )
        if (
            preferences["font_family"]
            and self.font_family_selector.currentData()
            != preferences["font_family"]
        ):
            self.font_family_selector.setToolTip(
                f'{preferences["font_family"]} is not installed; using the system font.'
            )
        else:
            self.font_family_selector.setToolTip(
                "Choose a readable installed font. Dyslexia-oriented fonts appear "
                "only when installed on this computer."
            )
        self._set_value(
            self.high_contrast_checkbox, preferences["high_contrast"]
        )
        self._set_value(
            self.increase_controls_checkbox, preferences["increase_controls"]
        )
        self._set_value(self.focus_mode_checkbox, preferences["focus_mode"])
        self._set_color_button(
            self.foreground_button, preferences["foreground_color"]
        )
        self._set_color_button(
            self.background_button, preferences["background_color"]
        )
        self.profile_description.setText(
            _PROFILE_DESCRIPTIONS.get(
                self.store.active_profile,
                "A custom profile with your saved accessibility preferences.",
            )
        )
        self.font_size_value.setText(f'{preferences["font_size"]} px')
        self.letter_spacing_value.setText(
            f'{preferences["letter_spacing"]} px'
        )
        self.word_spacing_value.setText(
            f'{preferences["word_spacing"]} px'
        )

    @staticmethod
    def _set_value(widget, value):
        previous = widget.blockSignals(True)
        if isinstance(widget, QComboBox):
            index = widget.findData(value)
            widget.setCurrentIndex(index if index >= 0 else 0)
        else:
            widget.setChecked(value) if isinstance(widget, QCheckBox) else widget.setValue(value)
        widget.blockSignals(previous)

    def _font_family_changed(self, index):
        if index >= 0:
            self._update(
                {"font_family": self.font_family_selector.itemData(index)}
            )

    def _select_profile(self, name):
        if not name or name == self.store.active_profile:
            return
        self.store.select_profile(name)
        self._load_current_profile()
        self.preferences_changed.emit(self.current_preferences)

    def _update(self, updates):
        preferences = self.store.update_current(updates)
        self._set_color_button(
            self.foreground_button, preferences["foreground_color"]
        )
        self._set_color_button(
            self.background_button, preferences["background_color"]
        )
        self.preferences_changed.emit(preferences)

    def _choose_color(self, key, title):
        current = self.store.current_preferences[key]
        color = QColorDialog.getColor(
            QColor(current) if current else QColor(),
            self,
            title,
        )
        if color.isValid():
            self._update({key: color.name().upper()})

    @staticmethod
    def _set_color_button(button, color):
        button.setText(color.upper() if color else "Theme default")
        button.setStyleSheet(
            f"background-color: {color};" if color else ""
        )

    def _profile_name(self, title, prompt, suggested=""):
        name, accepted = QInputDialog.getText(
            self, title, prompt, text=suggested
        )
        if not accepted:
            return None
        return name

    def _show_profile_error(self, error):
        QMessageBox.warning(self, "Accessibility profiles", str(error))

    def _create_profile(self):
        name = self._profile_name("Create profile", "Profile name:")
        if name is None:
            return
        try:
            self.store.create_profile(name)
        except ValueError as error:
            self._show_profile_error(error)
            return
        self._load_current_profile()
        self.preferences_changed.emit(self.current_preferences)

    def _duplicate_profile(self):
        name = self._profile_name(
            "Duplicate profile",
            "Name for the copied profile:",
            f"{self.store.active_profile} copy",
        )
        if name is None:
            return
        try:
            self.store.duplicate_current(name)
        except ValueError as error:
            self._show_profile_error(error)
            return
        self._load_current_profile()
        self.preferences_changed.emit(self.current_preferences)

    def _rename_profile(self):
        name = self._profile_name(
            "Rename profile",
            "New profile name:",
            self.store.active_profile,
        )
        if name is None:
            return
        try:
            self.store.rename_current(name)
        except ValueError as error:
            self._show_profile_error(error)
            return
        self._load_current_profile()
        self.preferences_changed.emit(self.current_preferences)

    def _delete_profile(self):
        answer = QMessageBox.question(
            self,
            "Delete profile",
            f'Delete the "{self.store.active_profile}" profile?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            self.store.delete_current()
        except ValueError as error:
            self._show_profile_error(error)
            return
        self._load_current_profile()
        self.preferences_changed.emit(self.current_preferences)

    def _reset_profile(self):
        self.store.reset_current()
        self._load_current_profile()
        self.preferences_changed.emit(self.current_preferences)
